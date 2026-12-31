# Kaye–Zalka EEA adaptation check

## Decision

The register-sharing algebra can be generalized from binary polynomials to polynomials over `GF(2^12)` when the EEA remainder order and degree bounds are maintained. The paper's low-space quotient register cannot be copied as an exact implementation: it caps the quotient at `3 ceil(log2 m)` bits and explicitly accepts a nonzero failure probability. Exact long division for this DQI input needs up to 18 field coefficients in the quotient, or 216 qubits.

The shared-register construction does not, by itself, establish a ≤60-workspace `A^-1 mod B` transform that also carries both split numerators. The exact Kaye–Zalka register count plus the 420-bit numerator payload is above the competition's 900-qubit limit. No KMB or gate count follows from this resource screen.

## What generalizes

Kaye–Zalka maintain two Euclidean pairs `(a,A)` and `(b,B)`, with quotient `q = floor(B/A)`, then update the coefficient and remainder pairs using the same `q`. Their space reduction uses a degree invariant to pack each coefficient/remainder pair into one polynomial register. The invariant is about polynomial degrees and leading terms, so its algebraic part applies over another coefficient field.

For `GF(2^12)[x]` with degree bound 17, each polynomial register needs 18 field coefficients, or 216 qubits. Two shared EEA registers therefore occupy `2 × 18 × 12 = 432` qubits. Four degree registers at 5 bits each plus the paper's shared decrement ancilla take 24 qubits; its synchronization flag and 2-bit counter take 3 more.

## Exact quotient width

The paper stores `q` in `3 ceil(log2 m)` qubits only after bounding its size probabilistically. At `m=18`, that is 15 qubits. Here, `q` is a polynomial over `GF(2^12)`, not a bit polynomial. A division quotient can have degree 17, requiring 18 × 12 = **216 bits**.

This width is not just padding. Choose `A` to be any nonzero constant and `B` any monic degree-17 polynomial. These are legal coprime inputs. Then `B/A` has 18 field coefficients; as `A` and the 17 lower coefficients of `B` vary, the quotient ranges over all nonzero leading coefficients and arbitrary lower coefficients. A 15-bit cap cannot represent it exactly. Since this task requires zero correctness errors, the paper's approximate cap is ineligible.

## Workspace screen

Replacing the paper's probabilistic quotient with a full 216-qubit register gives this adapted EEA workspace count:

```text
432  two register-shared EEA pairs
216  exact quotient polynomial
 24  four degree registers and shared scratch bit
  3  synchronization flag and counter
  H  halting counter, not quantified in the paper
---
675 + H qubits
```

Carrying the full 420-bit `(P0,P1)` payload alongside that EEA state gives `1,095 + H` qubits before any additional temporaries for `GF(2^12)` arithmetic. This exceeds the 900-qubit circuit cap by at least `195 + H` in the straightforward schedule.

Starting the EEA coefficient pair at `(0,P)` is algebraically attractive: the coefficient recurrence is linear, so its terminal coefficient is `P·A^-1 mod B`. It avoids outputting a separate inverse polynomial. However, Kaye–Zalka's two-register packing proof assumes a small initial coefficient (`1` and `0`). With `P0` of degree 17 (or `P1` of degree 16), a coefficient/remainder degree sum can reach 34 (or 33), while the packing invariant is bounded by 17. Thus the cited 432-qubit shared-state bound does not carry over to this numerator-carrying variant. Keeping the other split numerator also costs 204 bits.

The paper assumes a fixed irreducible binary modulus and a nonzero field input. Here `B` is variable and may be reducible; the EEA yields an inverse only on `gcd(A,B)=1`. A full DQI circuit also needs a reversible validity flag and an identity extension for invalid `D`. The paper's bitwise-XOR long-division cost does not estimate the 12-bit field multiplications and inversions needed by this variant.

## Next gate

Before any gate estimate, either prove a new degree/space invariant for the numerator-carrying coefficient state or give an exact streamed-quotient division that uncomputes each quotient digit without retaining a 216-bit `q`. Then include the invalid-domain extension and synthesize the actual KMB. Until one of those is shown, Kaye–Zalka is a design lead, not evidence that the #246/#247 bridge fits 60 spare qubits.

Reference: [Kaye and Zalka, *Optimized quantum implementation of elliptic curve arithmetic over binary fields*](https://arxiv.org/abs/quant-ph/0407095), especially the reversible long-division construction and register-sharing / space-count sections.
