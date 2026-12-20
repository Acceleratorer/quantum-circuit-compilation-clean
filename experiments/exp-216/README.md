# Exp-216 • Refit 44 chemistry columns and identity offsets

Run `python fit.py submission.zip verifiers/dfthcsos best.npz` with exp-208 and the official data. Then run `python offset.py submission.zip verifiers/dfthcsos best.npz` and `python test_offset.py`. Use one OpenBLAS thread for reproducibility.

The first 41 sweeps reproduce exp-210. After each subsequent block sweep we extrapolate by 75% of the last change, evaluating only projected iterates before extrapolation. Two-body error reached 20.546 mHa after 600 sweeps. Offsets cannot change this residual. For the saved weights, least squares approximates the parent one-body shift, then L-BFGS minimizes the squared one-body residual using eigenvalue derivatives with the assignment fixed locally. The initial 20-step line search stopped abnormally. Allowing 80 steps gave convergence at 21 iterations.

The official word evaluator matched both estimates to within 1e-9 Ha. Both errors exceed 20 mHa. This rules out the saved weights, without establishing a global bound. The unaligned weight basis also raises lambda_eff, which this feasibility test did not optimize. Future fits should change the leaf vectors or their grouping and account for cost during training. [Results](../../evals/2026-12-20-exp216/summary.json)
