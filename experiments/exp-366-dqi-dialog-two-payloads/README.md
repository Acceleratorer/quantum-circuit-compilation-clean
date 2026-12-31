---
id: exp-366
title: DQI Dialog EEA for the two-payload half-Bézout bridge
task: dqi
status: NO_GO_FOR_LITERAL_PORT_OPEN_FOR_FUSED_IN_PLACE_MAP
date: 2026-12-31
result: The optimized Dialog EEA is an exact variable-polynomial lead, but the paper's single-payload direct-division layout does not fit the two-payload #246 transform under 900 qubits. A fused in-place map remains unproved.
---

# Exp-366 — Dialog EEA for both half-Bézout payloads

## Source and relation to exp-365

Khattar et al., [*Verifiable Quantum Advantage via Optimized DQI Circuits*, v2](https://arxiv.org/html/2510.10967v2), revised 2026-11-18, gives two relevant improvements over the earlier Kaye–Zalka lead: deterministic in-register quotient handling for explicit EEA, and the Dialog trace for implicit Bézout access and direct modular division. The paper's Section III.2.3 describes Dialog construction; Table 5 gives `4n²` quantum–quantum field multiplications and `4nb + O(log n)` qubits for one direct modular division. The synchronized EEA's exact quotient storage relies on a degree-packing invariant and seeds Bézout coefficients with constants; it does not directly cover a high-degree numerator carried as a coefficient.

Exp-365 needs the same inverse action twice for a legal locator `D=A²+X B²`:

```text
U = A⁻¹ P0 mod B
T = A⁻¹ P1 mod B
H = (lc(P0), T, U)
```

Here `deg(B)=17`, `B` is monic, `P0` has 18 coefficients, `P1` has 17, and the preserved `(D,N)` representation has 35 field words each. The task is therefore a two-payload use of one variable EEA trace, not the paper's one-payload direct-division circuit.

## Space screen

Set `n=18`, `b=12`. The paper's Dialog contains `2n=36` field elements, or 432 qubits. The full numerator payload is 35 field words, or 420 qubits. If the legal `D→Dialog` encoding can be constructed and later reversed in place, Dialog plus payload needs 852 qubits, leaving 48 of the 900-qubit cap for metadata and scratch. This is a promising envelope, not a circuit: the encoding/recovery path and both payload updates have not been compiled.

For a literal sequential use of the paper's one-payload transform, the active pair needs 36 field words while the other numerator (17 or 18 words) remains live, alongside the 36-word Dialog. That is 89–90 field words = 1,068–1,080 qubits before control and arithmetic scratch, 168–180 over the cap. Reusing the same Dialog amortizes its construction, but does not remove the second live payload or establish an in-place two-payload application. A parallel two-RHS replay would naively need `6nb=1,296` qubits.

The open route is a fused reversible map on the 35-word payload, driven by the shared Dialog, with only the existing 60-qubit allowance and a proof that the monic-`B`, coprime legal `D` encoding can be restored. The Dialog trace construction is defined on polynomial pairs, but the paper's direct-division replay also computes `X⁻¹ mod B`; its Appendix F.2 helper requires `X` to be a unit modulo the chosen modulus. Legal inputs can have `X | B`: `A=1`, `B=X^17` gives `D=1+X^35`, whose 35th roots are distinct and lie in `GF(2^12)` because `35 | 4095`. The counterexample was checked with the exp-365 semantic decoder and exhaustive enumeration of all 4,095 nonzero field elements. The literal replay fails on this legal case. A possible repair is to select `α` with `B(α)≠0` and shift to `t=X+α`; one of 18 distinct fixed choices must work for degree-17 `B`, but reversible selection and exact replay over the reducible quotient ring remain unimplemented. One invalid-`D` flag fits in the raw qubit budget, but the paper does not supply a reversible identity extension or clean flag cleanup.

The smallest plausible schedule is to use the 35-word `D` register plus one clean 12-qubit slot to hold Dialog36, apply a fused 35-word controlled linear map to `(P0,P1)` in place, then reverse Dialog construction to restore `D`. That uses 71 field words = 852 qubits, leaving 48 qubits. The target map is a bijection for every legal `D`, so 36 words of payload scratch are not information-theoretically required. The missing circuit must also cover the legal `X | B` cases, either by a proved shifted-variable construction or another exact replay; no update sequence has been shown to apply both RHS through the compressed 35-word state.

## Cost screen

The paper's `4n²` direct-division bound is for one payload with its stated irreducible-modulus setup. At `n=18` that is 1,296 quantum–quantum field multiplications. Applying it independently twice would be 2,592 such multiplications before accounting for a shared Dialog or a fused schedule. The local GF(2^12) kernel has a 42-term bilinear multiplier, so multiplying those counts by 42 gives a rough 54,432 Toffoli terms for one independent pass or 108,864 for two. These are first-order arithmetic estimates, not native circuit measurements; the reducible, variable-modulus adaptation is not covered by the paper's count.

On this first-order model, the two-pass estimate is above exp-365's 94,017 static paid-gate component. That is enough to reject a literal port as an unmeasured score lead; it is not a lower bound on a fused circuit. A candidate must show a fused schedule and measure its exact KMB cost before implementation of the full syndrome decoder. The current official team best remains 34.03365 (submission 60773620); no submission was made from this screen.

## Decision

**Stop the literal Dialog port. Keep one narrow follow-up:** derive and prove a 35-word in-place transformation that applies the Dialog to both numerator payloads, preserves `lc(P0)`, restores `D`, handles invalid `D` as identity, and has a realistic cost below the existing component. If no such fused map is found, close this branch and return effort to the verified 316k lineage.

See the [structured evaluation](../../evals/2026-12-31-exp366-dqi-dialog-two-payloads.json) and [run log](../../log/2026-12-31-exp366-dqi-dialog-two-payloads.md).
