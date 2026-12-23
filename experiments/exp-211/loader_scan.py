"""Test single CCX deletions on the reachable states of each exp-208 loader."""

import io
import json
import sys
import zipfile

import kickmix as km
import numpy as np


def pack(values):
    return int.from_bytes(np.packbits(values, bitorder="little"), "little")


def unused_angles(words, edges):
    live = np.zeros((len(words), 76), dtype=bool)
    live[:, 0] = True
    unused = np.zeros_like(words, dtype=bool)
    for j, (parent, child) in enumerate(edges):
        unused[:, j] = ~live[:, parent]
        live[:, child] = live[:, parent] & (words[:, j] % 64 != 0)
        live[:, parent] &= words[:, j] % 64 != 32
    return unused


def spans(columns, value, care):
    """Can a free XOR of the output wires reproduce value on the required rows?"""
    basis = {}
    for column in columns:
        v = column & care
        while v:
            index = v.bit_length()
            if index not in basis:
                basis[index] = v
                break
            v ^= basis[index]
    value &= care
    while value:
        index = value.bit_length()
        if index not in basis:
            return False
        value ^= basis[index]
    return True


def apply(q, gates, full):
    for op, t, a, b in gates:
        if op == "CX":
            q[t] ^= q[a]
        elif op == "CCX":
            q[t] ^= q[a] & q[b]
        elif op == "X":
            q[t] ^= full
        else:
            q[t] = 0


def terminal_effects(gates):
    """Trace output differences backward. Mark nonlinear uses with fresh bits."""
    effects = [1 << i for i in range(128)]
    terminal = []
    for i in reversed(range(len(gates))):
        op, t, a, b = gates[i]
        if op == "CCX":
            if 0 < effects[t] < 1 << 128:
                terminal.append(effects[t])
            effects[a] ^= 1 << (128 + 2*i)
            effects[b] ^= 1 << (129 + 2*i)
        elif op == "CX":
            effects[a] ^= effects[t]
        elif op == "HMR":
            effects[t] = 0
    return len(terminal), len(set(terminal))


def trace_loader(source, k, words, unused):
    raw = source.read(f"dfthcsos/angle_k_{k}.kmb")
    circuit = km.Circuit.from_file(io.BytesIO(raw), format="kmb")
    buf = io.BytesIO()
    circuit.to_file(buf, format="kmx")
    n = len(words)
    full = (1 << (2 * n)) - 1

    def batch(j):
        if j < 0:
            return [0] * 35
        return [pack(words[:, 5*j + m] >> bit & 1) for m in range(5) for bit in range(7)]

    def ignored(j, m):
        return pack(unused[:, 5*j + m]) if j >= 0 else 0

    address = [pack(np.arange(n) >> bit & 1) for bit in range(11)]
    prev, curr = batch(k - 1), batch(k)
    before = address + prev + [0] * 82
    after = address + curr + [0] * 82
    q = [x | (y << n) for x, y in zip(before, after)]
    target = [y | (x << n) for x, y in zip(before, after)]
    care = [full] * 128
    for m in range(5):
        skip = ignored(k, m) | (ignored(k - 1, m) << n)
        for bit in range(7):
            care[11 + 7*m + bit] ^= skip

    gates, trials = [], []
    for index, line in enumerate(buf.getvalue().decode().splitlines()):
        op, *args = line.split()
        if op in ("APPEND_TO_REGISTER", "REGISTER", "CZ", "Z"):
            continue
        assert op in ("CCX", "CX", "X", "HMR") and "if" not in args
        wires = [int(s[1:]) for s in args if s.startswith("q")]
        if op == "CCX":
            trials.append((index, len(gates), q.copy()))
        gate = (op, wires[-1], wires[0], wires[1] if len(wires) > 1 else 0)
        gates.append(gate)
        apply(q, [gate], full)
    assert q == target
    return gates, trials, full, target, care


def scan(source, k, words, unused):
    gates, trials, full, target, care = trace_loader(source, k, words, unused)
    n = len(words)
    best = 2 * n
    survivors = []
    for index, pos, state in trials:
        apply(state, gates[pos + 1:], full)
        bad = 0
        for actual, expected, mask in zip(state, target, care):
            bad |= (actual ^ expected) & mask
        best = min(best, bad.bit_count())
        # Even allow noninvertible output maps and ignore measurement phases.
        columns = state + [full]
        if all(spans(columns, x, m) for x, y, m in zip(target, state, care) if (x ^ y) & m):
            survivors.append(index)
    count, distinct = terminal_effects(gates)
    return dict(slot=k, tested=len(trials), min_wrong_rows=best, affine_survivors=survivors,
                terminal_products=count, distinct_effects=distinct)


def run(archive):
    with zipfile.ZipFile(archive) as source:
        params = np.load(io.BytesIO(source.read("dfthcsos/submission.npz")))
        words = params["angle_words"]
        assert words.shape == (1219, 75)
        unused = unused_angles(words, params["tree_edges"])
        results = [scan(source, k, words, unused) for k in range(15)]
        return dict(addresses=len(words), unused_angles=int(unused.sum()),
                    tested=sum(r["tested"] for r in results), slots=results)


if __name__ == "__main__":
    print(json.dumps(run(sys.argv[1]), indent=2))
