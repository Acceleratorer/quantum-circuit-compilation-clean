"""Compare shared residual and paired BM feedback against direct BM."""
from pathlib import Path
import itertools
import random
import sys
import json

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parent / "exp-435-seventh-feedback"))
from seventh import p, km, ar, audit

bm = p.exp407.bm


def fixtures():
    ref = audit.load_module("fixture436", next(OUT.parent.glob("exp-426*/fixture_gate.py")))
    for label, weight, _, row in ref.fixtures(ref.field_powers()):
        yield label, weight, row
    rng = random.Random(43570)
    for _ in range(8):
        yield "uniform", None, [rng.randrange(4096) for _ in range(70)]
    for n in (1, 2, 4, 10, 35, 69, 70):
        yield "delayed", None, [0]*n + [rng.randrange(4096) for _ in range(70-n)]
    for weight in (1, 4, 16, 30, 34, 35):
        pts = rng.sample(range(1, 4096), weight)
        amps = [rng.randrange(1, 4096) for _ in pts]
        row = []
        for _ in range(70):
            v = 0
            for i, x in enumerate(pts):
                v ^= amps[i]
                amps[i] = p.FIELD.mul(amps[i], x)
            row.append(v)
        yield "exp435_power", weight, row


def shared(row, field):
    # Keep the current residual and the residual saved at the last growth.
    # The leading coefficient of saved is the previous nonzero discrepancy.
    live = list(row)
    saved = [1] + list(row[:-1])
    length = count = divisions = 0
    ds = []
    for i in range(len(row)):
        d = live[0]
        ds.append(d)
        f = field.mul(d, field.inv(saved[0]))
        divisions += int(bool(d))
        tail = live[1:]
        if f:
            for j, x in enumerate(saved[1:]):
                if x:
                    tail[j] ^= field.mul(f, x)
                    count += 1
        if d and 2*length <= i:
            length = i + 1 - length
            saved = live[:-1]
        else:
            saved = saved[:-1]
        live = tail
    return ds, count, divisions


def discrepancy(row, i, coeff, field):
    value = row[i]
    for x, y in zip(coeff, reversed(row[:i])):
        value ^= field.mul(x, y)
    return value


def paired(row, field, states):
    # Rebuild every state from the scheduled discrepancies.
    c = [1] + [0]*len(row)
    backup = c.copy()
    length, shift, last = 0, 1, 1
    ds, windows = [], []
    for i in range(0, len(row), 2):
        if i == 0:
            pair = [row[0], row[1] ^ field.mul(row[0], row[0])]
        elif length <= i//2:
            pair = list(row[i:i+2])
            for j in range(1, length+1):
                square = field.mul(c[j], c[j])
                for lane in (0, 1):
                    pair[lane] ^= field.mul(square, row[i+lane-2*j])
            windows.append((i, tuple(c[1:length+1]), tuple(pair)))
        else:
            pair = None
        for lane in (0, 1):
            n = i+lane
            d = pair[lane] if pair is not None else discrepancy(row, n, c[1:length+1], field)
            ds.append(d)
            if d:
                old = c.copy()
                f = field.mul(d, field.inv(last))
                for j, x in enumerate(backup[:len(c)-shift]):
                    if x:
                        c[j+shift] ^= field.mul(f, x)
                if 2*length <= n:
                    backup, length, last, shift = old, n+1-length, d, 0
            shift += 1
            ref = states[n+1]
            if (tuple(bm._trim(c)[1:]), tuple(bm._trim(backup)[1:]), length, shift, last) != ref.key():
                raise ValueError(("state", n, ref.key()))
    return ds, windows


def measure(row, field):
    states = bm.bm_prefix_states(row, field)
    refs = [discrepancy(row, i, st.c_coefficients, field) for i, st in enumerate(states[:-1])]
    residuals, count, divisions = shared(row, field)
    pairs, windows = paired(row, field, states)
    if residuals != refs or pairs != refs:
        raise ValueError((row, refs, residuals, pairs))
    return count, divisions, windows


def main():
    groups = {}
    gf4 = bm.GF2Field(2, 7)
    for row in itertools.product(range(4), repeat=6):
        measure(row, gf4)
    for label, weight, row in fixtures():
        count, div, windows = measure(row, p.FIELD)
        stats = groups.setdefault(label, dict(rows=0, paired=0, sequential=0, max_products=0))
        stats["rows"] += 1
        stats["paired"] += len(windows)
        stats["sequential"] += 34-len(windows)
        stats["max_products"] = max(count, stats["max_products"])
        if label == "exp435_power" and weight == 35:
            example = dict(nonzero_products=count, divisions=div,
                           product_only_toffolis=count*len(ar.tensor(12)))
    report = dict(gf4_length6=4096, gf12_length70=groups, weight35=example,
                  discrepancy_errors=0, state_mismatches=0)
    print(report)
    (OUT / "result.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
