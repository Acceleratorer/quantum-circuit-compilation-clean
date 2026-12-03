---
id: exp-149
title: Refreshed JackVD DQI archive audit against live gate
task: dqi
date: 2026-12-03
status: closed_no_go_source_gate
---

# exp-149 — refreshed JackVD DQI archive audit

## Evidence

- Dataset: `jackvd/dqi-dual-moment-decoder`.
- Archive: `dqi-derivative-quotient-and-public-waves.tar.xz`, SHA-256
  `939f71bc34fa04d2daba1080083fccddf47f5909bba2a75884406fb9ffd79d70`.
- The Q899 candidate reports mean Toffoli `313,186.63731445314` on the
  default panel and `313,187.2215234375` on the matched panel.
- The unchanged stock verifier reports 102,400 shots, zero value errors,
  zero phase errors, repetition factor `1.1912604648115832`, and default
  cost `301,529,172,643.8008`.
- The current live gate from exp-148 is `253,390,350,619.13818` DQI cost,
  equivalent to `266,619.8329335414` mean Toffolis at Q=890 with the fixed
  other components.

## Decision

The candidate is still `18.0037%` above the current source-owned gate and
the referenced generator commit is unavailable through the checked URL.
The archive is retained as public measurement context only. No source-owned
rewrite, large build, or competition submission is justified by this result.

