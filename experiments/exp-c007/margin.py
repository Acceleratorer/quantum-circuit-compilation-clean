"""Re-tune the inverse's rotation angles to widen its phase margin.

The verifier sets the synthesis error of each of the n_rot rotations to eps = pi * m / n_rot, where m is the smallest
tol(x) - |error(x)| over all x (in turns), and charges 0.56 log2(1/eps) + 5.3 T per rotation. The error is affine in
the angles: error(x) = c(x)/8 + sum_j angle_j y_j(x) / 2 - target(x) (turns), with c and y_j from phasemap.cpp. So the
widest margin for this circuit's arithmetic is a linear program in the angles, solved here by adding the worst
inputs to a small active set until no input is below the margin.

    python margin.py phase_dir            # report the margin and cost, then solve the LP and print new angles
"""
import argparse
import math
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

MAX_X, MASK = 3_133_452, (1 << 64) - 1


def reference(n):
    """target and tol in units of 2^-64 turns, as the verifier computes them (beta = 1, 24 bits)."""
    r = [math.isqrt((1 << 130) // x) for x in range(1, n + 1)]
    return (np.array([((v + 1) >> 1) & MASK for v in r], dtype=np.uint64),
            np.array([min(v >> 25, 1 << 63) for v in r], dtype=np.uint64))


def units(half_turns):
    n, d = Fraction(half_turns).as_integer_ratio()
    return (((n << 64) // d + 1) >> 1) & MASK


def cost(m_units, n_rot=33, t_base=4.0):
    eps = math.pi * m_units / 2**64 / n_rot
    t = t_base + n_rot * (0.56 * math.log2(1 / eps) + 5.3)
    return t, 1388.655630994188 + t / 4


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("phase_dir")
    ap.add_argument("--rounds", type=int, default=40)
    a = ap.parse_args()
    d = Path(a.phase_dir)
    c = np.fromfile(d / "clifford.u8", dtype=np.uint8).astype(np.uint64)
    rows = [s.split() for s in (d / "rotations.txt").read_text().splitlines()]
    words = (MAX_X + 63) // 64
    raw = np.fromfile(d / "rotations.u64", dtype="<u8").reshape(len(rows), words)
    y = np.unpackbits(raw.view(np.uint8), axis=1, bitorder="little")[:, :MAX_X].astype(bool)
    u = np.array([units(r[2]) for r in rows], dtype=np.uint64)
    target, tol = reference(MAX_X)
    theta = c << np.uint64(61)
    for j in range(len(rows)):
        theta += np.where(y[j], u[j], np.uint64(0))
    err = (theta - target).view(np.int64).astype(np.float64)
    tolf = tol.astype(np.float64)
    used = np.abs(err)
    m0 = float((tolf - used).min())
    print(f"current: min margin {m0:.6g} units ({m0 / 2**64:.4g} turns, {m0 / tolf[-1]:.4f} of the smallest tol), "
          f"worst ratio {float((used / tolf).max()):.6f}, binding x {int(np.argmin(tolf - used)) + 1}")
    t0, c0 = cost(m0)
    print(f"cost model: T {t0:.2f}, Toffoli-equivalent {c0:.3f} (verifier said 1627.707)")
    Y = y.T  # x by rotation
    active = set(np.argsort(tolf - used)[:3000].tolist()) | set(np.random.default_rng(0).choice(MAX_X, 3000, replace=False).tolist())
    n = len(rows)
    best = None
    for it in range(a.rounds):
        idx = np.array(sorted(active))
        Ya = Y[idx].astype(np.float64)
        # variables: d_0..d_{n-1} (units), m. maximize m.
        # e + Y d <= tol - m  ->  Y d + m <= tol - e ;  -e - Y d <= tol - m -> -Y d + m <= tol + e
        A = np.vstack([np.hstack([Ya, np.ones((len(idx), 1))]), np.hstack([-Ya, np.ones((len(idx), 1))])])
        b = np.concatenate([tolf[idx] - err[idx], tolf[idx] + err[idx]])
        res = linprog(np.r_[np.zeros(n), -1.0], A_ub=A, b_ub=b, bounds=[(None, None)] * n + [(None, None)], method="highs")
        dvec, m_lp = res.x[:n], res.x[n]
        e2 = err + Y.astype(np.float64) @ dvec if False else err + (y.T @ dvec)
        slack = tolf - np.abs(e2)
        m_all = float(slack.min())
        worst = np.argsort(slack)[:2000]
        new = [int(i) for i in worst if int(i) not in active]
        print(f"round {it}: active {len(idx)}, LP margin {m_lp:.6g}, true margin {m_all:.6g}, new inputs {len(new)}")
        if best is None or m_all > best[0]:
            best = (m_all, dvec.copy())
        if not new or m_all >= m_lp * (1 - 1e-9):
            break
        active.update(new)
    m1, dvec = best
    t1, c1 = cost(m1)
    print(f"tuned: min margin {m1:.6g} units ({m1 / m0:.3f}x), T {t1:.2f}, Toffoli-equivalent {c1:.3f} "
          f"(saves {c0 - c1:.3f}, score {36 * c1:.1f} vs {36 * c0:.1f})")
    np.save(d / "delta_units.npy", dvec)


if __name__ == "__main__":
    main()
