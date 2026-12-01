---
id: exp-121
title: Audit prvsiyan verifier-guided public optimizer
task: portfolio
date: 2026-12-02
status: closed_no_go_known_components
---

# exp-121 — `prvsiyan/verifier-guided-quantum-circuit-optimization`

This audit pulled the public notebook and its completed Kaggle output. The
notebook is a useful verifier-guided component selector, but it does not emit a
new DQI/invsqrt/chemistry generator. It scans attached archives, verifies
candidate units with the official verifiers, and assembles the cheapest
observed set.

## Evidence

- Kernel metadata lists `prvsiyan/vqcc-verified-best-of-circuits-1106a`,
  `prvsiyan/vqcc-frontier-components`, and public kernel sources from
  `atakanaldemir` and `goodpjw2008`.
- The completed output receipt is `../tmp/output-prvsiyan/receipts/verification.json`
  outside this Git repository. Its archive SHA-256 is
  `450b08e39978378cdd4cdbf79c21e624f6e8c0556ef0b0632f00c22d0ac4dd88`.
- Selected components are known public hashes:
  - invsqrt `4c903fac...` (`Q=36`, cost `60,145.769`)
  - DQI `3fb3bafb...` (`Q=900`, cost `306.423B`, one value error)
  - chemistry `721a4c28...` (`13,108T`)
- Official verifier receipts pass on the written archive, with local geometric
  mean `33.3544716094`. This is below our best completed Kaggle score `33.40290`
  and supplies no new source-owned component.

## Decision

`CLOSED_NO_GO_KNOWN_COMPONENTS`. Keep the notebook as a provenance and
verification reference only. Do not submit its archive and do not treat its
assembled circuits as a source-owned build. Reopen only if a future revision
adds a new generator or a measured component that clears the current DQI gate.

No Git-tracked circuit bytes were copied, no private kernel was launched, and
no competition submission was made.
