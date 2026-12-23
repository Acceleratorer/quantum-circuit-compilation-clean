# Exp-290: Necessary span gate for the frozen dictionary

Exp-289's dictionary has a relaxed numerical two-body error floor of **80.667774567 mHa**, above the 20 mHa gate. Weight-only optimization on these fixed vectors cannot meet that gate under this numerical calculation. Other angle dictionaries remain open.

For the full dyad dictionary D, SVD supplies an orthonormal basis Q. The best unrestricted tensor in its span is Q(Qᵀ T Q)Qᵀ. Allowing arbitrary coefficients across all dictionary entries relaxes grouping, PSD and rank constraints. Its residual norm is therefore a necessary floor for the grouped model. All 1,386 singular directions are retained; singular values range from 0.008819 to 4.64218. Dictionary reconstruction error is 1.02e-13; the doubly projected residual norm is 4.77e-14.

This is a floating-point exclusion of this fixed dictionary, not a formal proof or an exclusion of other vector choices. The actual exp-289 error is independently reproduced at 159.092638307 mHa. Total runtime is 19.11 seconds. No fitting or compilation follows.

`test_span_gate.py` passes 12 independent Kronecker least-squares comparisons and feasible-factor upper-bound checks. [Evidence](../../evals/2026-12-22-exp290/summary.json) records source/target hashes and residual checks. Run from the workspace root with the existing venv and `OPENBLAS_NUM_THREADS=2`; production requires a fresh `tmp/exp290` directory.
