---
id: exp-175
title: Verify and package the public portfolio
task: all
status: running
date: 2026-12-22
---

## Hypothesis

The exp-174 V6 circuit retains its advantage under the default verification schedule when paired with exp-171 DQI and exp-169 chemistry.

## Prediction

Expect inverse Q36, mean 1425–1427 Toffolis, cost 59850–59865, chemistry Q405 and 12862 Toffolis, and composite 33.683–33.686. Any verifier failure or hash mismatch rejects the package.

## Method

Run the official inverse and chemistry verifiers with default options on tmp/v6.kmb and tmp/portfolio_verify/dfthcsos. Reuse the full exp-171 DQI receipt only for identical bytes. Check 18 members with src/tools/package.py and recompute the local geometric mean. Keep competition assets local.

## Status

2026-12-22 chemistry passed, 18 hashes checked, default inverse running under PID 14412. Rebuild results with receipt.json when invsqrt.json is populated.
