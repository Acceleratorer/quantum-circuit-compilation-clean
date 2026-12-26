"""Can a rotation go? For each rotation whose angle is close to a T or Clifford angle, move it there, re-tune the
others by the margin LP, and price the result: one rotation fewer saves about 29 T, a narrower margin costs
0.56 * n_rot T per halving.

    python drop.py phase_dir [--limit 1e-6]
"""
import argparse
import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

sys.path.insert(0, str(Path(__file__).parent))
from margin import MAX_X, cost, reference, units  # noqa: E402


def solve(err, y, tolf, keep, rounds=40):
    """Widest margin with the rotations in `keep` free; returns (margin, deltas)."""
    used = np.abs(err)
    slack = tolf - used
    active = set(np.argsort(slack)[:3000].tolist()) | set(np.random.default_rng(0).choice(MAX_X, 3000, replace=False).tolist())
    Yk = y[keep].T
    best = (float(slack.min()), np.zeros(len(keep)))
    for _ in range(rounds):
        idx = np.array(sorted(active))
        Ya = Yk[idx].astype(np.float64)
        n = len(keep)
        A = np.vstack([np.hstack([Ya, np.ones((len(idx), 1))]), np.hstack([-Ya, np.ones((len(idx), 1))])])
        b = np.concatenate([tolf[idx] - err[idx], tolf[idx] + err[idx]])
        res = linprog(np.r_[np.zeros(n), -1.0], A_ub=A, b_ub=b, bounds=[(None, None)] * (n + 1), method="highs")
        d, m_lp = res.x[:n], res.x[n]
        s = tolf - np.abs(err + Yk.astype(np.float64) @ d)
        m = float(s.min())
        if m > best[0]:
            best = (m, d)
        new = [int(i) for i in np.argsort(s)[:2000] if int(i) not in active]
        if not new or m >= m_lp * (1 - 1e-9):
            break
        active.update(new)
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("phase_dir")
    ap.add_argument("--limit", type=float, default=1e-6, help="largest distance (half turns) to a T angle to try")
    a = ap.parse_args()
    d = Path(a.phase_dir)
    c = np.fromfile(d / "clifford.u8", dtype=np.uint8).astype(np.uint64)
    rows = [s.split() for s in (d / "rotations.txt").read_text().splitlines()]
    raw = np.fromfile(d / "rotations.u64", dtype="<u8").reshape(len(rows), -1)
    y = np.unpackbits(raw.view(np.uint8), axis=1, bitorder="little")[:, :MAX_X].astype(bool)
    u = np.array([units(r[2]) for r in rows], dtype=np.uint64)
    target, tol = reference(MAX_X)
    tolf = tol.astype(np.float64)
    theta = c << np.uint64(61)
    for j in range(len(rows)):
        theta += np.where(y[j], u[j], np.uint64(0))
    m0 = float((tolf - np.abs((theta - target).view(np.int64).astype(np.float64))).min())
    _, c0 = cost(m0, len(rows))
    print(f"base: margin {m0:.6g}, Toffoli-equivalent {c0:.3f}")
    eighth = 1 << 61
    for j, r in enumerate(rows):
        near = (int(u[j]) + eighth // 2) // eighth * eighth & ((1 << 64) - 1)
        off = (int(u[j]) - near + (1 << 63)) % (1 << 64) - (1 << 63)  # signed units
        if abs(off) / 2**63 > a.limit:
            continue
        th = theta - np.where(y[j], np.uint64(off % (1 << 64)), np.uint64(0))
        err = (th - target).view(np.int64).astype(np.float64)
        keep = [k for k in range(len(rows)) if k != j]
        m, _ = solve(err, y, tolf, keep)
        n_rot = len(rows) - 1 + (near % (1 << 62) != 0) * 0  # a T angle still counts as T, not a rotation
        if m <= 0:
            print(f"line {r[0]} {r[1]}: off {off / 2**64:.3g} turns -> infeasible (margin {m:.4g})")
            continue
        t1, c1 = cost(m, n_rot, 4.0 + (near % (1 << 62) != 0))
        print(f"line {r[0]} {r[1]}: off {off / 2**64:.3g} turns -> margin {m:.6g} ({m / m0:.3f}x), "
              f"Toffoli-equivalent {c1:.3f} ({c1 - c0:+.3f})", flush=True)


if __name__ == "__main__":
    main()
