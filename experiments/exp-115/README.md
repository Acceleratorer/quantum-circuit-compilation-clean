---
id: exp-115
title: Quantitative screen for H065, H139/H158, and H195
task: dqi
tests: tests/test_exp115_quantitative_screen.py
status: closed_no_go_quantitative_screen
---

# exp-115 — quantitative screen

This is a pre-build screen. It uses the current source-owned decoder and the
recorded DQI tie gate; it does not compile a D80 circuit or submit a candidate.

## H065 — 170T L inverse

The eligible final path does not call the generic `field.inverse(n=24)` (192T).
Its local pair is already specialized at 190T forward and 209T reverse, while
the ordinary external nodes use a 269T jet. Even a deliberately generous
counterfactual 22T credit on every counted local and jet inverse is only 3,212T,
5.55% of the required 57,861T reduction.

## H139/H158 — inverse scan cell

The scan has 4,095 points, 70 skipped, and 11T per active point: 44,275T in the
current measured path. Removing the entire scan would still leave a 13,586T
shortfall against the gate. The known 34-AND route is recorded as +19,961T;
H158's 29.04-AND break-even therefore cannot be admitted as a standalone build.

## H195 — rational places

The last two words (`u`, `v`) are live in `tail_inplace` and its undo path. The
mechanism has no source-owned value model, port, or cleanup schedule, so it is
not yet priceable and is not eligible for a full build.

**Decision:** close this screen as a quantified no-go. A future build needs a
new source-owned idea that covers the remaining gate, or a composed estimate
that is independently within the gate before any large compile is launched.
