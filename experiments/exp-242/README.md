# Exp-242 — Direct Chemistry column-rotation audit

The official `lambda_h2` uses native offset plus the column sum of native weights, then sums one quarter of the squared column L1 norms of the weights stacked with this augmented row. The NPZ's `H2_I` already stores that augmented row: `verify.native_inputs` subtracts the weight sum to recover the native offset. An initial suspicion that exp-215 used the wrong norm was therefore incorrect. This experiment explicitly checks the coordinate conversion and the official norm before searching.

```text
python test_rotate.py
python rotate.py candidate.zip verifiers/dfthcsos output
```

The input here is exp-240's verified public archive. Angles and loaders are fixed. For each pair of columns, the same piecewise-concavity argument used in exp-215 permits endpoint evaluation at row zero crossings over a quarter turn. `best_pair` directly evaluates every crossing and zero angle in chunks of 16 pairs. This avoids a defect found by the new test: a nearly-zero coefficient could make the old event sweep report a finite gain at angle zero. Every accepted step is checked by direct objective evaluation and preserves augmented row inner products. The NPZ stores the rotated augmented row directly; a native offset is recovered by subtracting rotated column sums when checking invariants.

The runnable regression check distinguishes the offset-only and official norms, checks the augmentation roundtrip, accepts beneficial rotations on seeded random data, and verifies monotonicity and preservation of all weight/offset inner products. The seeded example failed with the old event sweep and passes with direct endpoint evaluation.

On the actual archive all nine groups accept zero moves: 8,910 column pairs are checked with the official objective. This result covers pairwise rotations at this factorization, not finite simultaneous rotations or other factorizations. The simultaneous directional LP from exp-215 is not rerun here. Preserve the NPZ augmented row exactly after checking the native conversion: reconstructing it by subtraction and addition alone can change low floating-point bits. When every parameter array is exactly identical, reuse the official input metrics instead of repeating the same evaluation. Official metrics, equality flags and per-group results are saved in [the evaluation record](../../evals/2026-12-20-exp242/summary.json). No new loader or submission is justified by this search.
