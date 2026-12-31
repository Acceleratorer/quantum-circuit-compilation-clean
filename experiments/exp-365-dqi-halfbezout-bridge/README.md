---
id: exp-365
title: DQI half-Bézout reversible-prefix feasibility
task: dqi
status: OPEN_PREFIX_AND_COST_UNVERIFIED
date: 2026-12-31
result: The #246 phase stage fits the #247 data width, but its reversible syndrome prefix and invalid-input extension are absent; no full-circuit cost is established.
---

# Exp-365 — DQI half-Bézout reversible-prefix feasibility

## Pinned source states

- PR [#246](https://github.com/corcondor/gvqcc/pull/246), head `f88814465d71ec05d9585efb78a7da1aca560e8d`: `research/dqi316k_half_bezout/build_half.py`, `verify_half.py`, `half_receipt.json`, and `research/dqi_cutoff18_strict/HalfBezoutMagnitude.lean`.
- PR [#247](https://github.com/corcondor/gvqcc/pull/247), head `945c1a3ea8f34d0fb007dce04833a5a296842590`: `research/dqi316k_joint_crt/score_direct.py` and `FRONTIER_RECEIPT.md` define the pinned whole-circuit input and evidence.

## Width and interface

The #247 tape accepts 70 syndrome words of 12 bits: 840 data qubits plus 60 other qubits, total Q=900. The #246 phase stage accepts 35 12-bit words for `D` and 35 for `H`: the same 840 data bits plus 11 work qubits, total Q=851. The `E` masks are classical in both receipts. A second 840-bit copy of the syndrome cannot fit; the transform must reuse the existing state in place.

For legal squarefree degree-35 `D=A²+X B²`, with monic degree-17 `B` and `gcd(A,B)=1`, #246 represents `N=P0²+X P1²` using `H=(q0,T,U)`, where `q0=lc(P0)`, `T=A⁻¹P1 mod B`, and `U=A⁻¹P0 mod B`. The inverse is `P1=A·T mod B`, `P0=q0B+(A·U mod B)`. This establishes the algebraic inverse on the legal domain. It does not supply a reversible global extension for non-coprime or invalid `D`.

The PR's `decode(S)` and `half(D,N)` functions are classical test construction, not a KMB. The reversible syndrome transform `S↔(D,H)` and physical register seam are missing.

## Cost gate

The #246 in-place phase stage reports 94,017 static paid gates and mean 75,816.714 over 406 balanced diagnostic cases, with 406/406 cases passing. It is not the official scoring distribution or a complete DQI measurement. The #247 full tape reports Q=900, 318,333 static paid gates and 316,130.095 mean over 102,400 shots, with inherited correctness errors.

If the #246 stage replaced all current DQI work, two prefix passes together could spend at most about 240,183 mean gates to stay below 316,000; a symmetric split is about 120,092 per direction. To meet the fixed-component Top-1 gate of about 217,126 mean gates, only about 70,655 mean gates per direction remain after the #246 stage. Static-count screening gives 110,992 per direction under a 316,000 static cap. These are planning ceilings, not measured prefix costs; the input panels differ and the existing DQI pipeline may be reusable.

## Semantic screen and synthesis blocker

[`dnh_semantics.py`](dnh_semantics.py) implements the same-width classical bijection and identity extension for invalid `D`. It round-trips 64 random legal locators with arbitrary numerators and one singular locator. The [result receipt](semantic-result.json) records 840 data bits and reuse of the existing 420-bit numerator register. This is sampled semantic evidence, not a proof over all legal inputs or a KickMix/KMB circuit.

The fixture audit found only fixed-field GF(2^12) inversion and an older GF(2^24) multiplier block; none implements variable-polynomial `A⁻¹ mod B` for degree-17 `B`. Materializing that inverse takes 17 field words, or 204 qubits, above the 60-qubit workspace budget. The validity predicate, conditional transform, and cleanup have no native synthesis or measured gate cost.

The optimized DQI paper's v2 now supplies deterministic in-register quotient handling and a Dialog representation that supports direct modular division for variable polynomial pairs. It does not immediately solve this bridge: carrying `P0` or `P1` as the synchronized EEA coefficient breaks its degree-packing invariant, while Dialog's papered direct-division layout processes one payload and does not fit two live numerator payloads under 900 qubits. A fused 35-word two-payload map remains open. See the [v2 Dialog screen](../exp-366-dqi-dialog-two-payloads/README.md), the [literature note](../../literature/2026-12-31-reversible-polynomial-eea.md), and the [Kaye–Zalka resource screen](kaye_zalka_adaptation.md).

Next: only pursue the fused Dialog map if it has a proved 35-word in-place schedule, restores `D`, implements the invalid-domain identity extension, and fits the measured gate budget. Otherwise return to the verified 316k lineage. Any successor must still fix #247's recorded errors and pass the saved counterexamples, weights 0–35, zero/one-hot/dense mask cases, 102,400-shot official panels, independent salts, Lean, and native CI on the same full KMB. No DQI circuit source changed, and no KMB candidate was built or submitted.

See the [structured receipt](../../evals/2026-12-31-exp365-dqi-halfbezout-bridge.json) and [run log](../../log/2026-12-31-exp365-dqi-halfbezout-bridge.md).
