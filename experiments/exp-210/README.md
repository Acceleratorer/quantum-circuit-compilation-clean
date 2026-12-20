# Exp-210 • Reducing chemistry columns at fixed angles

Run `python experiments/exp-210/column_screen.py path/to/exp208/submission.zip path/to/verifiers/dfthcsos` from the repo with the official Kaggle data unpacked. The input is the [exp-208 archive](../exp-208/README.md). The script uses its angle_words table and the official fixed symmetry shifts. [Numerical results](../../evals/2026-12-20-exp210/summary.json) use Hartree.

We hold the 9 groups of 127 leaves fixed. Each group contributes a positive semidefinite matrix of rank at most C, so the total rank is at most 9C. The eigenvalue tail of the shifted reference requires at least 290 terms at the 20 mHa tolerance. The unrestricted projection onto the span of the decoded leaves leaves 12.381 mHa of residual. These lower bounds allow C = 44.

The search updates one group at a time by projecting the residual into its orthonormal basis and keeping the largest C positive eigenvalues. Starting with the parent, 41 sweeps reached 20.568 mHa at C = 44. This misses the 20 mHa cutoff. Other initializations could change the result. At fixed lambda_eff, reducing C by one would save 81 Toffolis per shot.

The 45-column control reached 19.587 mHa of two-body error. The official word evaluator reproduced it within 1e-9 Ha. After aligning columns to the parent and retaining H2_I, the one-body error reached 25.428 mHa and lambda_eff increased to 49.541. No candidate qualified for submission. A subsequent fit should jointly constrain both residuals and optimize the offsets.
