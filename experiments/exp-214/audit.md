# DQI source option audit

This audit is intentionally static. It records flags accepted by the frozen build and does not infer that an option preserves correctness.

## Active frozen configuration

`--rank62 --norm-pay --first-tail 17 --native-seed --terminal-guard --unconditional-scalar --cut 15 --base joint --variant timed-mask --consume-units --fuse-phase`

## Verification gate

A candidate is promotable only after a reproducible build, a circuit hash, and an official verifier run with zero value and phase errors. Static flags and cost estimates do not satisfy that gate.
