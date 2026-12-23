---
id: exp-f172
title: Rebuild and verify the ported 897-qubit decoder
task: dqi
status: done
date: 2026-12-22
result: Ported 897-qubit decoder reproduces its pinned hash and passes the official 102400-shot verifier at cost 422346240055.8793. It is valid but far above the verified public DQI frontier.
---

# exp-f172 - Rebuild and verify the ported 897-qubit decoder

## Hypothesis

The repository's pinned 897-qubit ported decoder may still be a viable prize-eligible route if it reproduces correctly and remains near the public DQI frontier.

## Provenance

Agniv Banerjee (somejoint) published this Apache-2.0 kit. See [NOTICE](../../src/dqi/NOTICE). Rebuilding establishes reproducibility only. Prize eligibility is undetermined.

## Method

Built the decoder with `src/dqi/pro_q2_897/build_897.py` in isolated mode and verified the generated `dqi.kmb` with the official competition verifier. The kit uses the pinned SHA-256 manifest in `src/dqi/MANIFEST.json`.

## Results

Build reproduced the exact published SHA-256 `b3354f60e459dcebe67910363e96498f8bb0aa7f699bc016ef962015c3732fd6`, with Q=897, static Toffoli count 454,477, 55,778,145 operations, and 103,164 classical bits.

The official verifier passed all 102,400 shots with zero value errors and zero phase errors. Measured cost was `422346240055.8793`, mean Toffoli count `440632.99798828125`, and Q=897.

The verified public DQI `52c16613d889` costs `304972132671.94635` at Q=900. The ported route is therefore about 38.5% more expensive despite its smaller width. It is not competitive at the current frontier.

## Conclusion

The correctness hypothesis held and the competitiveness hypothesis failed. The ported decoder remains a reproducible baseline and a valid target for structural research. It cannot be submitted as a Top-1 candidate without a large Toffoli reduction or a new construction.

## Status

2026-12-22: build and full official verification complete. No submission made.
