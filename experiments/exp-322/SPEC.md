# Continuous joint Chemistry compression gate

Try a distinct hypothesis from the earlier fixed-dictionary coefficient screens: update both normalized two-body vectors and their weights while reducing ensemble dimension C. Use established SciPy L-BFGS-B; no new dependency, GPU installation or global configuration change.

The immediate target is only the official two-body tensor error. With packed symmetric coordinates phi(u)=s_ij u_i u_j, X_rc=sum_b w_rcb phi(u_rb), minimize one half of ||X.T X - T||_F squared. T uses the fixed official symmetry shift. Normalize each raw vector and propagate its normalization derivative. This is a continuous relaxation, not a complete chemistry score or a quantized candidate.

Required gates, in order:

1. Match a small independent dense four-index tensor contraction and finite-difference gradients in every coordinate; preserve radial invariance.
2. Match the current NPZ's official two-body residual with decoded 7-bit vectors, and independently match the official X matrices.
3. Initialize fewer ensemble rows by orthogonally projecting each group's physical X onto its leading left-singular directions; full-size rotation must preserve the Gram tensor.
4. Run a bounded continuous joint fit, storing the lowest actually evaluated state and re-evaluating its checkpoint. No inferred winner from a stale optimizer callback.
5. Only a promising continuous fit may proceed to actual 7-bit encoding, one-body accuracy, lambda/gap and native loader/resource gates. Do not submit based on the relaxation.

The exact low-rank residual update now evaluates the spectral truncation without recomputing the full candidate tensor: if `D` is the removed rank-one row Gram, `||E-D||² = ||E||² + ||D||² - 2 Tr(E D)`. It gives C=44 residual 0.021343009028375055 Ha and C=36 residual 0.04593301050028841 Ha, both above the 0.020 Ha gate. The corresponding conditional heuristic Toffoli counts are 6,341 and 5,706 for the non-angle portion. Thus the attractive resource proxy does not survive the first continuous tensor gate.

C=36 gives latent rank 324 and passes the earlier unrestricted rank relaxation; R=9,C=32 has rank 288 and was numerically excluded by exp-314, so it is not trained. At retained loader cost, the official heuristic gives C=36 total 12,146 Toffolis versus current 12,862. Those are conditional proxies, not achieved resource counts.

Primary references: the packaged official `dfthcsos/verify.py` and `scoreinfra/dfthc_math.py`, pinned before execution, determine all competition conventions. [Low et al., section IV.1](https://arxiv.org/html/2502.15882v1#S4.SS1) describes DFTHC numerical optimization with tensor-error and resource-related terms. Our initial gate deliberately handles only tensor error; its result cannot replace the remaining verifier conditions.
