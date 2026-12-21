# Exp-257 — Full-domain InvSqrt phase-feature refit

The incumbent's 33 non-Clifford/non-T phase rotations cannot be reduced by the tested linear feature model. HiGHS reports infeasibility for every one of the 33 single-rotation deletions even with all remaining coefficient changes unbounded. This is a numerical result for fixed Boolean phase features and a fixed unwrapped phase representative, not an exact infeasibility certificate or a lower bound for every InvSqrt algorithm.

`features.py` traces the actual KMX circuit on packed classical truth tables, tracking X/CX/CCX/SWAP/CSWAP, HMR, classical bits and inherited conditions, plus exact 64-bit phase contributions. It takes one explicitly assigned measurement history (all HMR outcomes zero) across **all 3,133,452 legal x**. The final input and scratch states are checked exactly. The original circuit's phase meets the official target/tolerance on that whole fixed branch. Its worst ratio is 0.998823411844556 at x=484 and minimum absolute slack is 3.1877308952210637e-12 turns. The tiny difference from the native receipt's last digits comes from rounding each phase contribution to 64-bit units before summation; no native-equivalence precision claim is made at those last units.

The 33 features are recorded just before their arbitrary-angle Z_POW instructions. All are unguarded in this circuit. Five additional measurement assignments (all ones and four seeded patterns) on 39,600 selected inputs reproduce both features and complete phases exactly. This is a measurement-pattern sample, not proof over every measurement history. In contrast, the incumbent has independent [full native receipts](../../evals/2026-12-21-exp249/local_verifier.json); those receipts do not certify a modified coefficient set.

`fit.py` changes only the 33 phase coefficients. A generated-constraint LP maximizes absolute synthesis slack. Each solve starts from small-slack and uniformly spaced inputs; the proposed solution is scanned on the entire extracted domain and violating inputs are added. Angles use exact rational arithmetic and high-precision decimal serialization when forming a candidate. Provenance hashes bind the feature file to its source KMX.

The unrestricted control fit retains all 33 rotations and finishes after four LP solves, scanning all inputs each time. It reaches slack 3.1877328363925225e-12 turns; the predicted synthesis improvement is only 1.62e-5 T, below the candidate threshold and numerical significance for this purpose. Every single-rotation deletion is reported infeasible by the solver on its generated constraint subset. A preceding local-bounds run on the six smallest coefficients had also found none; it is retained separately in the [evaluation](../../evals/2026-12-21-exp257/fit_bounded_six.json).

The [full-branch metadata](../../evals/2026-12-21-exp257/features.json) and [unbounded search record](../../evals/2026-12-21-exp257/fit_unbounded_all.json) preserve scope and counts. No candidate binary is generated, no modified circuit receives a native PASS claim, and no new submission is made. The result changes the next action: a useful improvement needs different phase features/arithmetic or another component's resource reduction, rather than deleting these coefficients in the current phase model.

Independent tests check feature/phase arithmetic, measurement fix-ups and inherited guards, dirty-scratch rejection, a small exactly solvable phase LP, full residual scanning, exact angle serialization and deletion. Binary/large feature arrays remain in ignored storage.

```powershell
$env:OPENBLAS_NUM_THREADS='2'
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-257/test_features.py
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-257/test_fit.py
.\.venv\Scripts\python.exe -u tmp/github_publish/experiments/exp-257/features.py tmp/exp249/invsqrt.kmx tmp/competition_data_refresh/verifiers/invsqrt fresh_features
.\.venv\Scripts\python.exe -u tmp/github_publish/experiments/exp-257/fit.py fresh_features tmp/exp249/invsqrt.kmx fresh_fit
```

Only InvSqrt is opened. The source is the public Atakan v29 binary attributed in [exp-249](../exp-249/README.md).
