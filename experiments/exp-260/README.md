# Exp-260 — Additional InvSqrt phase features from input bits

Tested 23 additional phase functions: the constant function and each of the 22 input bits. For each, refit all existing phase coefficients, then separately force each of the six smallest existing rotations to zero. Across **161 LP cases**, no candidate clears the cost-improvement threshold. All 23 controls with the additional rotation are feasible in the feature model; all 138 deletion cases are reported infeasible by HiGHS on their generated constraint subsets.

The best cost result is input bit 9. Its minimum absolute phase slack rises from 3.187731003641281e-12 to 3.4169259772909152e-12 turns, about 7.19%. However, 34 rotations instead of 33 increase the predicted synthesis cost by **27.4996 T**, so the improvement in accuracy is not worth its circuit cost. No candidate binary is saved, verified natively, adopted or submitted.

`inputs.py` prepares the actual new parent from [exp-258](../exp-258/README.md), SHA `41ac27107e5494356d00fc8f5533ee6ef4729b0d3546183e10b5016c8806f18b`. It traces the complete fixed-HMR-zero branch on all 3,133,452 legal inputs, checks input/scratch restoration and phase tolerance, and extracts the existing 33 phase features. This is not validation of every measurement history. It uses exp-257's tested interpreter and the unchanged official reference function.

The added input-bit phase is a Z_POW on the restored input qubit after the parent circuit. The added constant phase uses X / Z_POW / X on the parent's cleared scratch q22. These additions require no extra Toffoli or qubit. Changing the existing rotation coefficients can still create measurement-history dependence; a positive numerical result would require independent native validation before adoption. None is claimed here.

`fit_inputs.py` reuses exp-257's generated-constraint solver with unbounded coefficient changes and its fixed original modulo-phase representative. Every feasible result is scanned over the whole extracted domain. These numerical LP results do not establish a lower bound for arbitrary phase functions or InvSqrt algorithms. Actual parsed rotation/T classifications and unchanged static Toffoli/qubit counts are checked before calculating the cost prediction.

The [metadata](../../evals/2026-12-21-exp260/features.json) binds the source KMX and feature-file hashes. The [search record](../../evals/2026-12-21-exp260/fit.json) includes all 161 outcomes. Large feature arrays and binaries remain ignored outside Git. Small tests independently verify positive/negative input and global phases, scratch restoration, zero changes and T-versus-rotation classification.

```powershell
$env:OPENBLAS_NUM_THREADS='2'
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-260/test_extra.py
.\.venv\Scripts\python.exe -u tmp/github_publish/experiments/exp-260/inputs.py tmp/exp258/inputs/invsqrt.kmb tmp/competition_data_refresh/verifiers/invsqrt fresh_features
.\.venv\Scripts\python.exe -u tmp/github_publish/experiments/exp-260/fit_inputs.py fresh_features fresh_fit
```

Only InvSqrt is opened. A more useful future phase feature would need information beyond these constant/single-input-bit functions, or a different arithmetic structure.
