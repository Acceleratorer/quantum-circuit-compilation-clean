---
id: exp-203
title: Move cubic inverse signs across value updates
task: invsqrt
status: planned
date: 2026-12-23
---

## Hypothesis

Combining quadratic phase gates at several times within a common classical guard can absorb a cubic phase after intervening nonlinear value updates.

## Prediction

At least one CCZ site admits a multi-time quadratic identity. Target at least 0.5 expected Toffolis saved and cost below 59140 on the full verifier.

## Method

Consider maximal contiguous regions without classical control changes or measurements. Expand every available Z and CZ at the region start and after each nonlinear update. Linear updates preserve the span. Test whether individual CCZ terms or sums can be removed using the expanded basis, with exact formal expressions for nonlinear products. Check surviving rewrites by truth tables or formal identities before full inverse verification.

## Status

2026-12-23 preregistered.
