# Exp-436 — Shared BM feedback over 70 symbols

[Classical results](result.json) cover the 203 Exp-426 fixtures, 21
Exp-435 sequences and all 4,096 length-six GF(4) inputs. Both schedules
agree with the direct BM discrepancies. The paired implementation also
reconstructs every intermediate C, B, L, shift and last discrepancy.

## Two residual arrays

Start with R=S and A=(1,S0,...,S68). Read d=R0 and f=d/A0.
The new R is the tail of R+f*A. On growth the new A is the old R
without its final entry. Otherwise truncate A by one. Thus the next
iteration reuses the discrepancy convolution instead of expanding two
reciprocal series for each correction.

For the same 35-point power sum, this takes 2,415 nonzero tail products
versus 38,494 in Exp-435. At 42 Toffolis per product the one-way subtotal
is 101,430. This excludes 70 divisions, locator construction, restoration
and phase evaluation. Two explicit 69-word arrays after the first step
would already occupy 1,656 qubits. Reject that literal storage layout.

## Paired feedback

For even n=2k greater than zero, if L<=k, use the connection polynomial
C before either update to obtain both discrepancies

    d[n+j] = S[n+j] XOR sum_{i=1..L} C[i]^2 * S[n+j-2i], j=0,1.

In characteristic two C squared has only even powers. In C*C*S at
degree n the terms of positive outer degree vanish because C*S
vanishes from L through n-1. For the odd result let C' denote the
updated connection polynomial. C*C'*S at degree n+1 gives the
next discrepancy by the same argument, since the new complexity
is at most n+1-L. Replacing C' by C adds a multiple of shifted B*C*S.
If L>0 the coefficient needed in B*C*S is at L plus the complexity
of the backup, so every referenced C*S term lies from L to n-1.
For L=0 the preceding symbols are zero. The first pair separately
uses S0 and S1 XOR S0^2. At L>k the classical code performs two
ordinary sequential updates.

## Native window and limits

[Window result](window.json) uses 840 raw input wires, four 12-bit
coefficient slots and one temporary AND wire. Each window squares the
coefficients by CNOT operations, updates two target words and restores
the coefficient slots. Verification compares both target words to the
direct sequential discrepancies, and checks all other wires and phase.
There were 34,694 window applications across 7,283 eligible pairs.
The 333 fallback pairs are covered only by the classical check.

The 49,980 static Toffolis total covers one traversal of all balanced
windows at k=1..34. It equals 84 times the sum of k. It excludes all
state updates, controls, coefficient routing and restoration. The host
loads each coefficient slice and the original bank for each pair.
A connected circuit would need to supply the slices coherently while
preserving the raw moments. Exp-435 already occupies 900 wires, so this
kernel cannot simply be appended. The next useful target is a reversible
representation allowing access to both the moments and a coefficient
slice without holding a separate connection polynomial.

## Reproduce

From the Git root with the project Python active

~~~powershell
python experiments/exp-436-shared-feedback/shared.py
python experiments/exp-436-shared-feedback/window.py
~~~

The latter stores a sample KMB locally and pins its digest in the receipt.
