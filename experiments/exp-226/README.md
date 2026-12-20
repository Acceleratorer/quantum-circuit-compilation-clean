# Exp-226 • Shared quadratic expressions in InvSqrt

Run `python windows.py submission.zip` with exp-208 and `python test_windows.py`.

The scanner propagates Boolean polynomials through X, CX, SWAP and CCX. Variables represent all 36 independent wires at the beginning of each window. It stops before measurements, phase gates, classical operations, changes of explicit condition or a CCX with a nonlinear control. Within a window, every nonlinear term is quadratic. For a common explicit condition, the polynomials describe the active branch. Nested condition changes are window boundaries.

The quadratic parts of all output wires span a vector space. Decomposing each basis form independently gives a candidate shared-product count. The alternating matrix of a scalar quadratic form has even rank. Half that rank is the minimum number of products of affine functions representing that form, with linear corrections allowed. This cost permits additional scratch space and does not synthesize an in-place reversible replacement.

The scanner found 26 windows containing 81 CCX gates. One window, KMX instructions 9276 through 9431, has two CCX gates but only one independent quadratic output form. Its alternating matrix has rank four, so it still needs two products. The other windows yielded no cheaper independent-form decomposition. These results leave broader windows, cross-window phase tracking and other product decompositions open.

Tests enumerate all products of four-variable linear functions and their two-product XORs, covering all 64 quadratic forms modulo affine terms. The resulting exact costs match the rank formula. Additional examples cover a shared-control reduction, two independent products, cancellation and phase/condition boundaries.

The [screen](../../evals/2026-12-20-exp226/summary.json) contains no replacement candidate. No archive or submission was created.

The public notebook [Dennis's coefficient audit](https://www.kaggle.com/code/dennis6886/qcc-circuit-cost-and-coefficient-audit) was inspected separately during this experiment. Its source describes sparse chemistry updates to the Areeb parent. None of its code or outputs was incorporated into this scanner.
