# Chemistry refit experiments

[Exp-f178](../experiments/exp-f178/README.md) and [exp-f179](../experiments/exp-f179/README.md) use one matrix per rank with W rows followed by H2_I. A common orthogonal column rotation preserves its Gram matrix. This fixes the two-body reconstruction, the first-order Hamiltonian correction and the energy gap. Only the sum of squared column L1 norms can improve. No descent was found on the exp-f175 weights.

[Exp-f180](../experiments/exp-f180/README.md) and [exp-f181](../experiments/exp-f181/README.md) vary H2_I with W fixed. For each assignment the gradient of a simple eigenvalue uses its eigenvector projector. At an assignment boundary the decoded error can jump. On the test direction four matches changed at +1e-6. Compare the competing assignments before trusting an error gradient.

The [official verification](../experiments/exp-f181/verifier.log) passed. A gain of 3.58e-11 GM comes with smaller safety margins and has no practical leaderboard value. Keep the original NPZ. Further work should change circuit structure or the factorization dimensions.

## Reproduce

Restore [exp-f175](public-portfolio.md) and install the competition verifier data. Run in PowerShell from the repository root.

```powershell
$env:OPENBLAS_NUM_THREADS = "1"
foreach ($id in 178..181) { .venv/Scripts/python.exe -m "experiments.exp-$id.run" }
.venv/Scripts/python.exe -I data/verifiers/dfthcsos/verify.py experiments/exp-f181/out/dfthcsos
```

The optimization reports list squared effective lambda, gap and squared one-body error in that order. The simulation is authoritative because the NPZ angle table is only an input to the optimizer.
