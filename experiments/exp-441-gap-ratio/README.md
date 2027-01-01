# Exp-441 · Reversible corrections after delayed growth

[Exp-440](../exp-440-sparse-pairs/README.md) left the high-complexity case with prior complexity J>0 and shift s≥3 to a classical series recurrence. These kernels evaluate the correction on the packed coefficients and restore them. The host still lays out the state for each shift and supplies the two incoming B²S coefficients. No host-computed ratio is used.

## Layout and cost

At even index n, L=n−s+1−J and 2L>n imply s+J≤n/2. Hence s≤33. Store C1 through C(s+1), the corresponding B coefficients padded with zeros, the pivot, two B²S coefficients, unused polynomial tails, the remaining symbols and two control words. Each fixture checks the 75-word capacity. The direct simulator touches the last wire with a cancelling CNOT pair to check all 900 wires. The recursive implementation touches only the active span of that same layout.

Overwrite B by R=B/C in increasing degree. For degree i, XOR C_i and the products C_j R_(i−j) for 1≤j<i into B_i. Add the pivot times R_s and R_(s+1) to the respective lanes, then reverse the solve. The entire transformation is an involution. Both tests start the reverse direction from independent sequential BM outputs.

The [direct circuit](result.json) passed 5,456 cases each way, one forced sample per allowed (n,s,J). The [recursive circuit](fast.json) passed 496 independently seeded samples per direction at n=68, covering every allowed (s,J). Both check all active wires and phase. The recursive solve handles the left half first, applies a Toeplitz product to the right half, then solves the right half. For equal blocks [[A,B],[D,A]] share A(x+y) and add (A+B)y and (D+A)x to the respective outputs. At s=33 the charge falls from 47,208 to 23,268 Toffoli-like gates per direction.

## Budget decision

[Dynamic programming](budget.json) maximizes only the recursive correction subtotal over BM growth histories. A concrete power sum with unit amplitudes on all 35th roots of unity attains the maximum. Only moments 0 and 35 are nonzero. The length grows at indices 0 and 35, producing 16 charged pairs with odd shifts 3 through 33. Recomputing the ratio costs 178,416 one way or 356,832 round trip for this history alone.

This is a worst-case diagnostic for the proposed schedule. It does not estimate the competition mean or imply the witness appears in the evaluator. Even granting free selection, repeated solves are expensive on sustained gaps. Next test retaining the ratio across updates, or use direct convolution during a long gap. A connected implementation must also price selection, layout changes and preparation of B²S.

Run from the repository root with the project Python environment.

~~~powershell
python -B experiments/exp-441-gap-ratio/gap.py
python -B experiments/exp-441-gap-ratio/fast.py
python -B experiments/exp-441-gap-ratio/price.py
~~~
