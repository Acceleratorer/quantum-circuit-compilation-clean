---
id: exp-113
title: Integration v6/v7 source-model admission audit
task: dqi
tests: tests/test_exp113_integration_audit.py
status: closed_no_go_source_gate
result: both source models are worse than the retained D80 baseline; native release evidence is incomplete
---

# exp-113 — integration v6/v7 admission audit

The retained source packet contains two older integration directions:

| Direction | Q | Source mean T | Delta vs D80 baseline |
|---|---:|---:|---:|
| D80 baseline | 890 | 359,300.734 | 0 |
| integration_v6 | 889 | 383,177.84819089656 | +23,877.11419089656 |
| integration_v7 | 889 | 383,156.1974647618 | +23,855.4634647618 |

Both packets explicitly say their values are source expectations, not native
whole-decoder or official verifier measurements. Their manifests require fresh
full builds, joined panels, and four fresh original verifier salts; those jobs
have not run. Even the source-model proxy remains about 103.4B above the
257.362B common-R tie gate.

## Decision

`CLOSED_NO_GO_SOURCE_GATE`. Do not launch either full build or submit from
these packets. A future direction must first beat the retained D80 source line
by a measured five-digit native-T margin and satisfy the complete release
receipt chain.
