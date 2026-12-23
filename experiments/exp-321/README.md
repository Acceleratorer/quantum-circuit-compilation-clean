# Exp-321: Rotation screen on the changed numerical InvSqrt basis

This independently screens the numerical circuit from team submission 60327337, hash `62082632...`. Exp-319 already checked it on every legal x at one native shot each; it had no whole-input cost improvement. Its fixed-HMR0 phase-feature columns nevertheless differ from incumbent `469dd662...` on the selected sample, so old-parent coefficient-fit results are not treated as a proof for this parent.

The sample contains **41,894 unique legal x**: x=1..19,600, 2,500 low-slack inputs from the incumbent's pinned full-domain feature receipt, the new native receipt's worst-relative-error input x=50,071, and 20,000 seed-321 random draws before deduplication. Both source circuits restore input/scratch and meet phase tolerance on the sample under the reused exact-branch interpreter. Ordered feature hashes, feature multiset and complete sampled phases all differ between the two parents. This does not establish that their full linear spans differ.

The generated-constraint numerical LP refits all 33 coefficients, then tries deleting each of the 33 rotations separately, allowing unbounded changes to the others in the same unwrapped phase representative. **All 34 cases finish**. The control's estimated synthesis saving is only **0.0000016968 T**, below the 1 T emission threshold. All 33 deletion cases are reported infeasible by HiGHS on their generated constraint subsets. There is no emitted candidate, new native simulation or submission.

These are selected-input HMR0 model results, not exact infeasibility certificates or lower bounds for every circuit/arithmetic design. No candidate is promoted from the sample to a whole-input or all-measurement-history claim. The result rules out no broader feature family than the stated numerical screen.

The source circuits, official verifier, old full feature archive, new source KMX, sample-x bytes and extracted feature file are hashed. Small comparison and fit records are in [the evaluation folder](../../evals/2026-12-23-exp321/). Circuit binaries and NumPy feature arrays remain ignored.

```powershell
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-321/sample_basis.py
$env:OPENBLAS_NUM_THREADS='2'
.\.venv\Scripts\python.exe -u tmp/github_publish/experiments/exp-321/screen_rotations.py
```

Run from the workspace root with the pinned two numerical sources, exp-315 full feature receipt and official InvSqrt verifier. Use fresh output directories; existing evidence is preserved. The fit reuses exp-257's existing solver, residual scan and exact angle renderer, and checks parsed width/Toffoli invariance for every feasible proposal.
