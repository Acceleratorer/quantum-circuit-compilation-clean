# Generic boundary-coordinate data isometry screen

Result: **5 data-only passes** among 211 distinct static regions having exactly
one active Toffoli in the exp-276 histories. Of those regions, 184 meet the
conservative raw-span requirements: 5 pass, 168 have a control changing along
the nonlinear direction, and 11 have singular linear part. Another 27 are
excluded: 22 contain PUSH/POP, 3 contain another static Toffoli-like gate, and
2 contain conditional data operations.

| Passing source lines (inclusive, 1-based) | Survivor data map |
| --- | --- |
| 1707–1713 | Nonlinear; one Toffoli conjugated by affine gates suffices conditionally |
| 10536–10543 | Affine survivors, nonlinear output mask zero |
| 10568–10575 | Affine survivors, nonlinear output mask zero |
| 10791–10798 | Affine survivors, nonlinear output mask zero |
| 10823–10830 | Affine survivors, nonlinear output mask zero |

All five are observed in patterns 0, 1, and 276, with matching sampled entry
relations. For 1707–1713 the entry target and measured wire are both q35,
sampled relation is q35=0, and u=v=16384 in the 35-coordinate basis. The other
four use entry target and measured wire q19, with sampled relation q19=q18.

For each accepted raw interval, its sole sampled relation over constant and
36 wires determines the entry target as an affine function of the other 35
wires. The audit treats those 35 coordinates as fully independent, and the
entry control product as one formal atom F. X/CX/SWAP then give exactly
`y = Mx + c + uF` after dropping the final HMR wire. Exact binary elimination
computes rank and inverse. With M invertible, `v = M^-1 u`; if both control
linear forms have zero parity on v, the nonlinear shear preserves its controls
and is an involution. A nonzero v therefore gives a Toffoli conjugated by an
invertible affine map; zero v gives an affine survivor map.

Phase-only Z/CZ/Z_POW/NEG operations do not affect this data calculation.
CCZ counts as another Toffoli-like gate and is excluded in this first pass.
The scan also excludes intermediate HMR, explicit conditions on data gates,
and unsupported operations.

**This is conditional data algebra, not a circuit rewrite.** Entry relations
come from sampled inputs and three fixed measurement histories. They have not
been established over all legal inputs or all histories. The dropped HMR
wire's phase effects, measurement corrections, and rotations are not verified.
The four affine-survivor passes still contain a nonlinear phase computation.
No full circuit using 35 qubits, cost improvement, phase equivalence, or native
verification is claimed. Whole-domain entry relations and phase/HMR treatment
remain prerequisites for any rewrite.

Pinned source SHA256:
`be09b25a3bbfb4b0904558130dd88d1497859db68a11faa6261cfaf553a556b0`.
Pinned exp-276 pressure JSON SHA256:
`db8e1e7d0a1ceaccb255f7e146175cd56c395321150bdb0c0ec10b9daf7307c5`.
Full region rows and small witness sets are in the [archived evaluation](../../evals/2026-12-21-exp277/data_isometry.json),
copied from `tmp/exp277/data_isometry.json`. The runner preserves an existing result.

Verification uses the existing environment without installs:

```powershell
.\.venv\Scripts\python.exe tmp\github_publish\experiments\exp-277\test_data_isometry.py
.\.venv\Scripts\python.exe tmp\github_publish\experiments\exp-277\data_isometry.py
```

Tests exhaust all eight assignments of three independent input bits, for
eight affine dependency choices and both constants. They compare direct scalar
gate execution against the symbolic survivor map and invert every passing map.
They also cover a singular matrix, a nonbijective control-shift failure, and
conditional-data rejection. Both commands passed; no source changed.
