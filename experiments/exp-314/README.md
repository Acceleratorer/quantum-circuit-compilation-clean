# Exp-314: Numerical Chemistry rank feasibility

This experiment uses an unrestricted positive-semidefinite matrix relaxation of the Chemistry tensor. It reproduces the retained official tensor residual, **0.01999999998100001 Ha**, before computing the spectrum of the symmetric 2,926 by 2,926 target. Source and verifier identities are pinned in the [evaluation record](../../evals/2026-12-23-exp314/).

The numerical minimum rank at 20 mHa is 290. Rank 288 has residual floor 0.02051434980845 Ha and is excluded by this numerical comparison. Ranks 320, 384 and 480 have floors 0.01174312810575, 0.00498411676477 and 0.00162953358772 Ha. This is not an interval-certified bound.

Passing the relaxation does not provide grouped, normalized, quantized factors. No vectors, weights, angles or loaders were constructed. Resource shapes assume the retained effective lambda and loader cost. Aggregate proxies use the **historical exp-308 reference 33.81236**, not the newer account result, and are not measured Kaggle scores. The original receipt's `current_measured_portfolio_score` field is annotated in `provenance.json`; new runs use `historical_reference_portfolio_score`.

The next independent Chemistry step requires a feasible grouped factorization and verified quantization, followed by official tensor and circuit checks. A favorable spectral floor alone cannot justify a submission.

```powershell
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-314/test_rank_shapes.py
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-314/rank_shapes.py
```

Run from the workspace root with the pinned retained NPZ, official verifier and exp-258 metric receipt. The full analysis requires a fresh `tmp/exp314` directory. Large spectra remain ignored; the compact JSON result is archived. The small check covers indefinite spectra, rank truncation and an independent rotated-matrix residual.
