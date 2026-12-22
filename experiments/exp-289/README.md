# Exp-289: Fixed-grid covariance refit

Direct Chemistry two-body error falls from **160.244434742 to 159.092638307 mHa** in 100 sweeps. Setup takes 59.94 seconds, the phase including terminal checks 22.56 seconds, and total time 82.49 seconds. It stops at the sweep limit while still improving, above the 20 mHa gate.

The exp-228 block covariance method is applied to exp-286's new quantized dictionary, initialized from its actual weights. Each group receives a rank-revealing SVD. Updates project the residual target into group coordinates and retain at most 19 positive eigenvalues. The dictionary right inverse recovers minimum-norm weights. Words/U/tree stay fixed. All 22 production dictionaries have rank 63; maximum condition number is 66.66.

Dense checks run at sweep 1, every tenth sweep and completion, followed by independent final decoding. Output SHA-256: `cf9c82a8f22ce9da57d72963d508ad599467cfd3d6ac23824e07146b2470263b`. `test_covariance.py` passes 60 direct block descents, PSD/rank checks and singular-dictionary recovery. [Evidence](../../evals/2026-12-22-exp289/summary.json) pins source/target hashes. These different runs do not establish a speed comparison with L-BFGS. One-body, offsets, normalization, full metrics and compilation remain untested.
