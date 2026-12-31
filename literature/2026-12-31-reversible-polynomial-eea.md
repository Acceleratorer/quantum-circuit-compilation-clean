# Reversible polynomial EEA lead — 2026-12-31

## Source

Phillip Kaye and Christof Zalka, [“Optimized quantum implementation of elliptic curve arithmetic over binary fields”](https://arxiv.org/abs/quant-ph/0407095), 2004.

## What may transfer

The paper describes a reversible extended Euclidean algorithm for polynomial inversion and uses register sharing to reduce space. That is a relevant design lead for the `(D,N)↔(D,H)` step in [exp-365](../experiments/exp-365-dqi-halfbezout-bridge/README.md).

## Why it is not yet an eligible solution

The paper applies the algorithm to inversion in `GF(2^m)` with a fixed irreducible modulus. Exp-365 needs inversion modulo a variable degree-17 polynomial over `GF(2^12)`, plus a reversible fallback for non-coprime inputs. The paper's stated space bound also limits the quotient register to `3⌈log m⌉` bits and relies on a nonzero failure probability bound; that approximation cannot meet the competition's zero-error requirement.

For an exact degree-17 quotient over `GF(2^12)`, the quotient register can require 216 qubits. The straightforward shared-EEA schedule plus the full split-numerator payload totals `1,095 + H` qubits before field-arithmetic scratch, above the 900-qubit cap. Initializing the coefficient pair with `(0,P)` returns `P·A⁻¹ mod B`, but does not satisfy the paper's degree-packing invariant for high-degree `P`. The [detailed resource screen](../experiments/exp-365-dqi-halfbezout-bridge/kaye_zalka_adaptation.md) records the calculation. This rules out that direct adaptation, not every streamed or in-place design.

## 2026-12-31 v2 DQI paper update

Khattar et al.'s [v2 paper](https://arxiv.org/html/2510.10967v2), revised 2026-11-18, supersedes the earlier quotient-truncation objection for its synchronized EEA: it stores quotient data in shared-register padding under a degree-packing invariant. That schedule seeds the Bézout coefficient with a constant, however; initializing it with `P0` or `P1` to directly obtain `P·A⁻¹ mod B` violates the invariant at the legal degree bounds.

The paper's Dialog path is more promising for the variable polynomial pair. One direct division uses a 36-field-element Dialog plus a 36-field-element active vector at `n=18`, `b=12`; it does not cover both #246 payloads at once. Keeping the other 17/18-field numerator live raises the simple sequential layout to 1,068–1,080 qubits, and the paper supplies no fused 35-word in-place two-payload map. Appendix F.2 also computes `X⁻¹ mod P`, so its literal replay fails for legal `B` divisible by `X`; for example, `A=1`, `B=X^17` gives squarefree, split `D=1+X^35`. The shifted variable `Y=X+α` repairs this algebraically for reducible moduli when `B(α)≠0`; the identity matched direct modular division in 129 classical checks. Its reversible selector and schedule with the two payloads remain uncompiled. See the [exp-366 screen](../experiments/exp-366-dqi-dialog-two-payloads/README.md). Exp-365 still needs a reversible identity extension for invalid `D`.
