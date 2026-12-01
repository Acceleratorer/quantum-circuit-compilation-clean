---
id: exp-120
title: Frontier refresh after exp-119 public DQI scan
task: portfolio
date: 2026-12-02
status: closed_no_go_frontier_refresh
---

# exp-120 — Frontier refresh and build-queue decision

This is a short audit of the post-exp-119 public frontier. It records the
fresh leaderboard gap, the newly pulled public kernels, provenance, and the
resource gate used to decide whether to launch a private build or submit.

## Snapshot

- Live rank 1: `35.08412` (Entangled Team).
- Best own submission: `33.40290`; team best is approximately `33.40293`.
- Gap to rank 1: approximately `1.68122` points.
- Retained source-owned DQI baseline: `Q≈890`, mean `T≈359,300.734`.
- Common-R DQI gate: approximately `257.362B`; required reduction is roughly
  `57,861` mean Toffolis at `Q<=900`.

## Frontier refresh

The scan pulled and inspected newer public kernels from
`ghazarosbarseghyan91`, `darkgobelin`, `b05204047elias`, `manwithacat`,
`goodpjw2008`, `areebbb`, `alexchilton`, `kozykappa`, and `pablodiegoo`, plus
`junmiaotiao/qcc-portfolio-assembly`. The strongest observations were:

- `goodpjw2008/qcc-shorter-chemistry-loaders-lb-33-4054` assembles known public
  components. Its receipt reports invsqrt cost `60,145.769` (`Q=36`), DQI
  `306.423B` (`Q=900`, one observed error), chemistry `13,108T`, and no new DQI
  generator.
- `areebbb/qai-trim-the-loader-tune-the-circuit-33-40543` pins known public
  DQI/invsqrt/chemistry artifacts; it supplies no new DQI construction.
- `alexchilton/33-41-lb-which-circuits-survive-private-salt` explicitly audits
  circuits it did not create. `kozykappa` and the chemistry/invsqrt kernels are
  likewise assembly or component-refit work.
- `manwithacat/how-the-newest-circuit-families-work` provides useful static
  analysis but no source generator for the strongest 900Q DQI. Its 37Q inverse
  decompiler is not yet a parametric generator.
- The fused DQI kernels from `ghazarosbarseghyan91` use known public
  `6f78ecdd`/`b183c793`-family artifacts and do not add an eligible DQI design.

No newly inspected source-owned DQI design has a measured or screened path to
`257.362B`.

## Decision

`CLOSED_NO_GO_FRONTIER_REFRESH`. Do not launch a private kernel or competition
submission from this refresh. Keep the source-owned baseline and reopen the
build queue only when a new DQI algorithm or source-level transformation has a
resource screen near the common-R gate.

No compiled public circuit was copied into a source-owned build, no private
kernel was launched, and no submission was made.
