"""Eliminate phase monomials over the legal input vectors."""

import hashlib
import json
import sys
from itertools import combinations_with_replacement
from pathlib import Path

import kickmix as km
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "exp-f189"))
from scan import BASE, inputs, scan

PAIRS = list(combinations_with_replacement(range(37), 2))


def solve(wires, target):
    pivots = {}
    for j, (a, b) in enumerate(PAIRS):
        v = wires[a] & wires[b]
        mask = 1 << j
        while v:
            k = v.bit_length()
            if k not in pivots:
                pivots[k] = v, mask
                break
            row, x = pivots[k]
            v ^= row
            mask ^= x
    answer = 0
    while target:
        k = target.bit_length()
        if k not in pivots:
            return None
        row, x = pivots[k]
        target ^= row
        answer ^= x
    return [pair for j, pair in enumerate(PAIRS) if answer >> j & 1]


def main():
    path = BASE / "out/invsqrt.kmb"
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    assert digest == json.loads((BASE / "invsqrt.json").read_text())["circuit_sha256"]
    rows = str(km.Circuit.from_file(path, format="kmb")).splitlines()
    records = {i: {"gate": r} for i, r in enumerate(rows, 1) if r.startswith("CCZ")}
    samples = {}
    xs = inputs()
    for mode in ["0", "1", "random", *range(202, 266)]:
        if mode == 202:
            xs = np.concatenate(
                [
                    np.arange(1, 8193, dtype=np.uint64),
                    np.random.default_rng(202).integers(
                        1, 3133453, 24576, dtype=np.uint64
                    ),
                ]
            )

        def inspect(line, indices, q, ones, mode=mode, xs=xs):
            rec = records[line]
            if "rejected" in rec:
                return
            a, b, c = indices
            current = [*q, ones, q[a] & q[b] & q[c]]
            if line in samples:
                current = [
                    (old << len(xs)) | x
                    for old, x in zip(samples[line], current, strict=True)
                ]
            result = solve(current[:-1], current[-1])
            if result is None:
                rec.pop("terms", None)
                rec.update(
                    rejected=mode,
                    draws=len(xs),
                    combined_draws=current[-2].bit_length(),
                )
                samples.pop(line, None)
            else:
                samples[line] = current
                rec.update(terms=result)

        scan(rows, mode, xs, inspect=lambda *_: None, inspect_phase=inspect)
        rem = [i for i, r in records.items() if "rejected" not in r]
        print(mode, rem, flush=True)
        if not rem:
            break
    (HERE / "results.json").write_text(
        json.dumps({"sha256": digest, "survivors": rem, "sites": records}, indent=2)
        + "\n"
    )


if __name__ == "__main__":
    main()
