# Exp-215 • Chemistry column rotations

**Numerical caveat:** The event sweep can misreport gains after nearly-zero crossings. [Exp-242](../exp-242/README.md) reruns the pairwise search with direct endpoint evaluation. The NPZ's `H2_I` already stores the augmented row `w_B`, as `verify.native_inputs` confirms, so stacking it here uses the correct official norm. The plain-language description below uses "identity offset" loosely for that stored coordinate.

Use exp-208 as input. Run `python rotation.py submission.zip verifiers/dfthcsos` with the official data including the fixed shifts, then `python joint.py submission.zip` and `python test_rotation.py`.

Stack W and H2_I in each group. Right multiplication by an orthogonal matrix preserves all row inner products including those involving the identity offset. Thus the reconstructed terms and energy gap stay fixed in exact arithmetic. The variable cost is proportional to the sum of squared column L1 norms.

For two columns, between successive zero crossings the objective is a sinusoid plus a constant. Its second derivative is nonpositive there by Cauchy-Schwarz applied to the signed projections (each cross projection is bounded by the corresponding L1 norm). Hence it suffices to check the endpoints over a quarter turn. The scan found no decrease across 9 × 990 pairs.

For simultaneous rotations, write the tangent as XH with H skew-symmetric. Minimize the first directional derivative of half the sum of squared L1 norms over independent entries of H in [-1,1]. At exact zeros use an absolute value epigraph. All nine LPs returned zero within solver tolerances. This leaves finite simultaneous rotations and changes to the factorization open.

Twenty seeded small tests compare the sweep with explicit evaluation at all crossings and compare the LP objective with the directional derivative at its returned solution. The official word evaluator returned identical [metrics](../../evals/2026-12-20-exp215/summary.json) before and after the scan because no update was accepted. No archive submitted.
