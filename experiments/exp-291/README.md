# Exp-291: Group scaling with inverse native offsets

This bounded Chemistry probe changes per-group weight magnitude while keeping all angle words and existing loaders fixed. For positive group scales s, use w'=s*w and native offset V'=V/s. Since X is linear in w, V'X'=VX: the complete one-body shift, its decoded accuracy and eigenvalues remain unchanged in exact arithmetic. The two-body tensor changes and must pass its original 20 mHa gate.

The nine variables are a=s². Cache the original dense residual, group tensor inner products and their residual inner products. The squared two-body error is then an anchored quadratic in a-1. The normalization and energy gap are evaluated directly from the rescaled weights/offsets, including both the column L1 norm and native-offset squared norm. This changes the per-group augmented Gram and is outside exp-252's fixed-Gram exclusion.

SLSQP tries bounds of 0.1%, 1% and 10% around a=1, at most 300 iterations each, using analytic objective/accuracy derivatives. A successful optimizer flag alone is insufficient: retain only feasible objective decreases, then evaluate actual serialized coordinates with the unchanged official word evaluator and compare both errors and normalization against the cached model. The numerical two-body cap reserves 1e-12 Ha below the threshold. Other native accuracy/domain checks remain mandatory.

`test_rescale.py` checks 20 independent dense norm/residual models, 120 scalar derivatives and inverse-offset invariance. The runner pins the retained Chemistry NPZ SHA-256 `06e259ba9cfda30b26905149977e8ab8e0bf294247a00de488081d7c73e69e30`, preserves its words/tree, and requires a fresh `tmp/exp291` directory. Only a directly feasible improvement saves `candidate.npz`. Word-level evaluation is separate from full native verification and submission; no score is established by this experiment alone.

The [completed run](../../evals/2026-12-22-exp291/summary.json) takes 326.78 seconds including setup and official checks. All three SLSQP attempts stop with "Positive directional derivative for linesearch" after 35/33/33 iterations. Their tiny predicted normalization reductions violate the strict accuracy cap, so none is accepted. The final parameters and official metrics remain unchanged; no candidate is saved or submitted. This solver outcome is not an impossibility or optimality certificate. Exp-292 tests the linearized objective on the same quadratic accuracy ellipsoid directly.

The official verifier also confirms that submitted symmetry shifts are replaced by the fixed baseline shifts in `load_inputs`; altering those parameters is unavailable.

Run from the task workspace with the existing venv and `OPENBLAS_NUM_THREADS=2`:

```powershell
.venv/Scripts/python.exe tmp/github_publish/experiments/exp-291/test_rescale.py
.venv/Scripts/python.exe -u tmp/github_publish/experiments/exp-291/rescale.py
```
