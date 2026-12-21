# Exp-252 — Exact Chemistry rotation bound

The retained Chemistry coefficients already minimize the two-body normalization over every factorization with the same per-group augmented row Gram matrices. In particular, no orthogonal column rotation can improve this normalization in real arithmetic. This is a constrained result, not global Chemistry or resource optimality.

For each group let `A` stack the 127 rows of the NPZ's `W` and its stored `H2_I` row. The latter is the augmented coordinate w_B, as checked against the official native conversion in [exp-242](../exp-242/README.md). The official two-body normalization is

$$f(A)=\frac14\sum_c\left(\sum_i|A_{ic}|\right)^2
=\frac14\sum_{i,j}\sum_c|A_{ic}A_{jc}|
\geq\frac14\sum_{i,j}|(AA^T)_{ij}|.$$

Equality holds precisely when each row pair's nonzero column products have a consistent sign. Orthogonal column rotations preserve `AA^T`; the same bound also applies to any other factor with that Gram matrix. At the retained coefficients, all nine groups have **zero conflicting ordered row pairs**. Thus the lower bound is attained. The floating-point totals both display 268.54222071235677, but approximate numerical equality is not the certificate.

`certificate.py` counts signs using integer matrix products. For each row pair it separately detects the presence of positive and negative products, without multiplying floating-point coefficients. There is no zero tolerance: tiny stored nonzeros, including subnormals, are included. With 45 columns the int64 counts cannot overflow. The exact sign conclusion applies to the serialized coefficients interpreted as real numbers. Last-bit numerical changes in an official floating-point evaluation are outside this algebraic claim.

At fixed two-body vectors, this augmented Gram also fixes native-offset inner products, one-body shifts and the energy gap. A column rotation therefore cannot improve effective normalization by altering some other physical term. This does not exclude changing the Gram, vectors, grouping, parameter approximation, or loader implementation. Varying shape may also change resource costs even when normalization is fixed.

The [certificate](../../evals/2026-12-21-exp252/certificate.json) identifies the exact exp-240 NPZ hash and every group's sign counts and numerical bound. No circuit family other than Chemistry is opened.

An initial bounded search attempted 4/8-column random orthogonal starts followed by up to 150 pair-descent steps. It was cancelled after the certificate made further search unnecessary. The [partial record](../../evals/2026-12-21-exp252/partial_rotation_search.json) has 190 completed logged starts and no accepted moves; an interrupted stage may contain additional unlogged starts. This is not a complete search or native verification. Only the owned process was stopped, after PID, creation time and command-line identity checks.

`blocks.py` now checks the certificate before searching and skips this incumbent immediately. The [gated run](../../evals/2026-12-21-exp252/gated_search.json) verifies that behavior. `test_certificate.py` checks coherent, conflicting, zero, underflow-scale and actual subnormal inputs, plus 15 independent brute-force sign comparisons. `test_blocks.py` checks covariance, accepted improvements on independent small examples, start counts and zero input. No new candidate is justified, so no full native verifier or Kaggle submission is made here.

```powershell
$env:OPENBLAS_NUM_THREADS='2'
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-252/test_certificate.py
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-252/test_blocks.py
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-252/certificate.py tmp/exp240_alex/submission.zip certificate.json
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-252/blocks.py tmp/exp240_alex/submission.zip tmp/competition_data_refresh/verifiers/dfthcsos fresh_output
```
