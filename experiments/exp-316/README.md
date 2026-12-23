# Exp-316: Pair-parity phase features for numerical InvSqrt

This independent numerical experiment uses the account-best InvSqrt audited in [exp-315](../exp-315/README.md). It adds one phase feature `x_i XOR x_j` after the parent's restored input register: CNOT, Z_POW, CNOT. The two CNOTs restore the input and add no Toffoli or scratch wire. The small runnable test checks this phase on all four two-bit inputs, both signs, zero change and parsed T/rotation classification.

The completed 300.187-second run covers **78 of 231 pairs, 156 cases**. All 78 controls retain 34 rotations and have negative predicted cost savings; all 78 targeted deletions are reported infeasible by HiGHS on generated constraint subsets. The best control, bits 3 and 4, raises minimum slack from 2.233204723575688e-12 to 2.4433618513132595e-12 turns, but its extra rotation costs an estimated **27.2238249211 T** more overall. No candidate binary is emitted and no submission is made. The remaining 153 pairs are unsearched.

For each selected pair, the existing exp-257 generated-constraint LP refits all 33 original coefficients plus the new coefficient, then separately tries deleting original rotation 30. Every feasible solution is scanned across all 3,133,452 extracted input rows on the fixed HMR0 branch. This is a numerical fixed-feature, fixed-phase-representative calculation, not a proof over all measurement histories or all possible InvSqrt algorithms.

The pair order starts with the 15 pairs among bits 0..5, followed by a seed-316 permutation of the other pairs. There are 231 planned pairs and two targeted cases per pair. The default 300-second budget is checked between LP calls, so elapsed time can exceed it by one call. The raw receipt records precisely which cases completed; an incomplete scan must not be described as covering every pair.

A candidate is emitted only when its estimated rotation-synthesis saving exceeds 1 T, with parsed Toffoli-like count fixed at 1,559 and width fixed at 36. This estimate includes the new rotation and changes in static T classification. It is not a native score: any emitted candidate still needs independent official verification before adoption.

```powershell
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-316/test_parity.py
$env:OPENBLAS_NUM_THREADS='2'
.\.venv\Scripts\python.exe -u tmp/github_publish/experiments/exp-316/parity_fit.py --seconds 300
```

Run from the workspace root with exp-315's pinned `full_phase/features.npz` and `source.kmx`. Use a fresh output directory (`--output`); existing evidence is preserved. Large arrays and candidate binaries remain ignored. Compact results, source/helper hashes and runtime versions belong in [the evaluation folder](../../evals/2026-12-23-exp316/).

`--continue-from <summary.json>` continues a candidate-free completed/budget-complete report into a fresh output directory. Source/features, domain, seed, margin and the exact ordered case prefix must match. Inherited cases are copied unchanged and skipped during computation; the previous report hash is recorded. Candidate-bearing reports require separate artifact review and are rejected by this continuation path. `test_prefix.py` covers partial-pair continuation and rejection of reordered cases, mismatched sources/features and unreviewed candidates. The new time budget applies only to new cases; elapsed time is also recorded cumulatively. See [exp-318](../exp-318/README.md) for continuation of this particular bounded run.

Separate public-output leads were identified through Kaggle CLI metadata searches for `invsqrt` and `inverse square root`, sorted by `dateRun`: [Areeb's existing source](https://www.kaggle.com/code/areebbb/qai-hidden-costs-of-quantum-circuits-33-88501), [Alex Chilton's newer portfolio](https://www.kaggle.com/code/alexchilton/33-89-lb-which-circuits-survive-private-salt), and [KozyKappa's adaptive phase refinement](https://www.kaggle.com/code/kozykappa/vqcc-33-87811-lb-adaptive-phase-refinement). Their notebook algorithms were not inspected in this experiment. A title or aggregate score does not establish a better InvSqrt output; only a separately extracted, identified and verified numerical artifact could do that.
