---
id: exp-108
title: v74 deferred phase repair plus chemistry refit
task: portfolio
status: scored
date: 2026-12-01
tests: source notebook receipt; archive member hash check; exact official verifier receipts
---

# exp-108 — v74 deferred phase repair portfolio

This candidate combines the public deferred phase-repair inverse square root
with the v74 chemistry refit and the same multi-salt DQI component.

## Components

- `invsqrt.kmb`: `c04bf1d09ff7e51bede10680cdeef79e87781dfa5c179fa2bea34f28a4cafa87`
- `dqi.kmb`: `3fb3bafb43fe78f55c2d3f8b8ca996dd20738f177992cef3fca227b481ffcc0f`
- `dfthcsos/submission.npz`: `4f814bfec859ef805b6b543cd2f40984c5fc9b2cca5a5552e638cece1bfa79f2`
- 15 chemistry loader members: matched exactly against the v74 source receipt.

## Verification

The published v74 receipt reports PASS for all three official verifiers:

- invsqrt: cost `60159.25084103902`, 36 qubits, 200,540,928 shots
- DQI: cost `306423123329.58777`, 900 qubits, 102,400 shots
- chemistry: cost `249036082.33492184`, 405 qubits, 78,016 shots

The downloaded archive has 18 members and every member SHA-256 matches the
receipt. Local default-salt geometric mean against the repository reference
costs is `33.35197983843037`. This is a projection, not a leaderboard score.

## Decision

Submit only this v74 archive. Do not submit the older deferred archive whose
chemistry member is the previous release.

## Submission

Kaggle completed submission 59199813 with public score `33.40293`. The leaderboard snapshot at `2026-12-01T13:04:51Z` places Accelra at rank `142`; rank 1 is `35.04794`, a gap of `1.64501`. Private score is not exposed by the CLI yet.
