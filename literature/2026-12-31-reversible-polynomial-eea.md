# Reversible polynomial EEA lead — 2026-12-31

## Source

Phillip Kaye and Christof Zalka, [“Optimized quantum implementation of elliptic curve arithmetic over binary fields”](https://arxiv.org/abs/quant-ph/0407095), 2004.

## What may transfer

The paper describes a reversible extended Euclidean algorithm for polynomial inversion and uses register sharing to reduce space. That is a relevant design lead for the `(D,N)↔(D,H)` step in [exp-365](../experiments/exp-365-dqi-halfbezout-bridge/README.md).

## Why it is not yet an eligible solution

The paper applies the algorithm to inversion in `GF(2^m)` with a fixed irreducible modulus. Exp-365 needs inversion modulo a variable degree-17 polynomial over `GF(2^12)`, plus a reversible fallback for non-coprime inputs. The paper's stated space bound also limits the quotient register to `3⌈log m⌉` bits and relies on a nonzero failure probability bound; that approximation cannot meet the competition's zero-error requirement.

For an exact degree-17 quotient over `GF(2^12)`, the quotient register can require 216 qubits. The straightforward shared-EEA schedule plus the full split-numerator payload totals `1,095 + H` qubits before field-arithmetic scratch, above the 900-qubit cap. Initializing the coefficient pair with `(0,P)` returns `P·A⁻¹ mod B`, but does not satisfy the paper's degree-packing invariant for high-degree `P`. The [detailed resource screen](../experiments/exp-365-dqi-halfbezout-bridge/kaye_zalka_adaptation.md) records the calculation. This rules out that direct adaptation, not every streamed or in-place design.
