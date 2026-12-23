---
id: exp-f203
title: Move cubic inverse signs across value updates
task: invsqrt
status: done
result: No cubic signs eliminated in 32 regions.
date: 2026-12-23
---

## Hypothesis

Combining quadratic phase gates at several times within a common classical guard can absorb a cubic phase after intervening nonlinear value updates.

## Prediction

At least one CCZ site admits a multi-time quadratic identity. Target at least 0.5 expected Toffolis saved and cost below 59140 on the full verifier.

## Method

Consider maximal contiguous regions without classical control changes or measurements. Expand every available Z and CZ at the region start and after each nonlinear update. Linear updates preserve the span. Test whether individual CCZ terms or sums can be removed using the expanded basis, with exact formal expressions for nonlinear products. Check surviving rewrites by truth tables or formal identities before full inverse verification.

## Results and conclusion

No matches. All 32 sites occurred in separate regions. Fourteen had a larger phase basis after nonlinear updates, with rank reaching 766 compared with the initial 667. Even the enlarged bases could not express their respective signs. The prediction failed. No new circuit to verify.

[Phase analysis](phase.py) treats region inputs as independent. This leaves identities on reachable inputs open. A guarded site can use a sign controlled by its own classical bit throughout the region, since no classical bit changes inside. The [tests](../../tests/test_multitime_phase.py) include a known two-time identity, an independent sign and a snapshot regression.

## Status

2026-12-23 screen complete. Keep exp-f188 inverse.
