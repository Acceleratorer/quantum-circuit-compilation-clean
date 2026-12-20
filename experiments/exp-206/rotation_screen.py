"""Screen local phase edits on exp-205. Run with the path to submission.zip."""

import hashlib
import io
import json
import math
import sys
import zipfile
from fractions import Fraction
from itertools import combinations

import kickmix as km
import numpy as np
from scipy.optimize import linprog

SHA = "6b4fea0dd9f213401097b9ac8caee5293ed24acb5604a502c2dee14a98b92d42"
N = 3133452
SCALE = 1e11


def activation_matrix(archive):
    with zipfile.ZipFile(archive) as source:
        data = source.read("invsqrt.kmb")
    if hashlib.sha256(data).hexdigest() != SHA:
        raise ValueError("Expected exp-205 InvSqrt")
    circuit = km.Circuit.from_file(io.BytesIO(data), format="kmb")
    buf = io.BytesIO()
    circuit.to_file(buf, format="kmx")
    lines = buf.getvalue().decode().splitlines()
    angles = []
    for i, line in enumerate(lines):
        if not line.startswith("Z_POW "):
            continue
        _, wire, angle, *condition = line.split()
        if (Fraction(angle) * 4).denominator == 1:
            continue
        assert not condition
        angles.append(round(Fraction(angle) * 2**63))
        # Encode each rotation's input as one distinct bit below 1/8 turn.
        lines[i] = f"Z_POW {wire} {2.0 ** (len(angles) - 37):.40f}"
    assert len(angles) == 33
    tagged = km.Circuit("\n".join(lines) + "\n")
    batch = 1024
    sim = km.Simulator(batch_size=batch, seed=206)
    reg = km.array(list(tagged.register_data["x"]))
    flags = np.empty(N, dtype=np.uint64)
    for start in range(0, N, batch):
        xs = np.minimum(np.arange(start + 1, start + batch + 1), N)
        sim.clear_for_shot()
        sim.write_across_shots(reg, ((xs >> np.arange(22)[:, None]) & 1).astype(bool))
        sim.do(tagged)
        size = min(batch, N - start)
        flags[start:start + size] = [
            int(sim.read_shot_phase(i) * 2**36) % 2**33 for i in range(size)
        ]
    return np.unpackbits(flags.view("u1").reshape(-1, 8), axis=1,
                         bitorder="little")[:, :33], np.array(angles, dtype=np.uint64)


def screen(bits, angles):
    target = np.fromiter((((math.isqrt((1 << 130) // x) + 1) // 2) % 2**64
                          for x in range(1, N + 1)), dtype=np.uint64)
    # The parent passes. Its residual modulo 1/8 turn identifies the local error.
    residue = ((bits @ angles - target + 2**60) % 2**61).astype(np.int64) - 2**60
    error = residue * (SCALE / 2**64)
    tolerance = SCALE / 2**24 / np.sqrt(np.arange(1, N + 1))
    ratio = float(np.max(abs(error) / tolerance))
    if abs(ratio - 0.9988234118645649) > 1e-7:
        raise ValueError(f"Unexpected parent error {ratio}")
    active = np.argpartition(tolerance - abs(error), 512)[:512]
    b = bits[active].astype(float)
    e, t = error[active], tolerance[active]
    a = angles.view("i8") * (SCALE / 2**64)

    def fit(matrix, residual):
        k = matrix.shape[1]
        return linprog(np.r_[np.zeros(k), -1],
                       A_ub=np.column_stack((np.vstack((matrix, -matrix)), np.ones(2 * len(t)))),
                       b_ub=np.r_[t - residual, t + residual],
                       bounds=[(None, None)] * k + [(0, None)], method="highs")

    parent = fit(b, e)
    assert parent.success
    survivors = []
    edits = [(j,) for j in range(33)] + list(combinations(range(33), 2))
    for edit in edits:
        cols = list(edit)
        matrix = np.delete(b, cols, axis=1)
        if len(edit) == 2:
            matrix = np.column_stack((matrix, b[:, cols].sum(axis=1) % 2))
        result = fit(matrix, e - b[:, cols] @ a[cols])
        if result.success:
            survivors.append(list(edit))
        elif result.status != 2:
            raise RuntimeError(result.message)
    return dict(parent_sha256=SHA, inputs=N, worst_ratio=ratio, constraints_inputs=len(t),
                margin_upper_turns=-parent.fun / SCALE, deletions=33, parity_merges=528,
                survivors=survivors)


if __name__ == "__main__":
    print(json.dumps(screen(*activation_matrix(sys.argv[1])), indent=2))
