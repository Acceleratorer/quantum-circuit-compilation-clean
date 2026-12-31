# Exp-369: controlled product cost lead audit

## Result

The public notebook's `free-control mult + 2 CCZ` row is a cost scenario, not a reversible circuit construction. This audit falsifies only the literal interpretation that an unconditional free product, followed by CCZ phase corrections, implements the controlled product. It does not rule out other measurement-assisted identities; those remain open.

## Source and measured primitive counts

Source: [Xudong Zhang, “VQCC dqi cost anatomy per-position mult”](https://www.kaggle.com/code/xudongzhang/vqcc-dqi-cost-anatomy-per-position-mult) (`xudongzhang/vqcc-dqi-cost-anatomy-per-position-mult`, kernel id 156520216).

The saved Kaggle kernel output log records KickMix GF(2^12) measurements:

| Primitive | Toffoli-like count | CCX | CCZ |
| --- | ---: | ---: | ---: |
| `ixor_gf2_mul` with control | 75 | 75 | 0 |
| `ixor_gf2_mul` without control | 63 | 63 | 0 |

The controlled row also records 481 CX and 144 CZ; the free row records 481 CX and 0 CZ. These are source-kernel measurements retrieved with `kaggle kernels output`, recorded in `run.log`. The notebook's scenario table estimates a score impact for a hypothetical free-control rewrite, but provides no circuit, exact identity, or implementation for that rewrite.

## Local decoder comparison

In `src/dqi/pro_q2_897/exp/arithmetic/field.py:486-500`, `mul_xor0` is the local rank-42 multiplier. In `src/dqi/pro_q2_897/final_decoder/decode.py:62-67`, `masked_update` first forms 12 bits with `init_and(F, a, z)`, then calls `mul_xor0` unconditionally and applies HMR. The direct arithmetic subtotal is therefore 12 control-AND CCX + 42 multiplier CCX = 54 CCX, before HMR, phase replay, and cleanup costs.

## Narrow counterexample

Let `F=0`, `x=1`, `f=1`, and `z=0` in one product bit. The intended controlled update is `z ^= F*(x*f)`, so `z` remains 0. The literal unconditional free multiply instead applies `z ^= x*f`, changing `z` to 1. CCZ can change phase but cannot restore the value bit. Therefore that bare substitution is not equivalent. Additional value-correcting logic or a different measurement-assisted identity could change the analysis; neither is specified by the notebook's scenario row.

## Scope

This is a source and counterexample audit, not a new circuit or official verifier run. No candidate, score, submission, or general impossibility claim is asserted. The other measurement-assisted identities remain open for a concrete reversible derivation and verification.

## Provenance

- The [structured evaluation receipt](../../evals/2026-12-31-exp369-dqi-controlled-product-audit.json) records this audit's unique receipt id, source artifacts, hashes, measurements, and scope.
- `run.log` contains the retrieval command and the relevant lines from the saved Kaggle kernel output log.
- The downloaded notebook and KickMix binary remain in the ignored `tmp/` staging area; they are not copied into this experiment folder.
