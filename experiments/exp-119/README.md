---
id: exp-119
title: Audit public DQI source leads after the Q831 refresh
task: dqi
date: 2026-12-02
status: closed_no_go_public_dqi_source_scan
---

# exp-119 — Public DQI source-lead audit

This bounded audit checked the newest public Kaggle kernels and source
artifacts for a **source-owned** DQI construction that could approach the
current common-R gate. It used metadata, pulled notebook/source text, and
published resource receipts. It did not copy compiled public circuits, launch
a private kernel, or submit a candidate.

## Gate

- Current rank 1: `35.08412`.
- Best own submission: `33.40290` (team best approximately `33.40293`).
- Retained source-owned DQI baseline: approximately `Q=890`, mean
  `T=359,300.734`.
- Common-R DQI bill: approximately `257.362B`.
- Required reduction: approximately `57,861` mean Toffolis at `Q<=900`.

## Findings

| Candidate | Source/provenance | Quantitative screen | Decision |
|---|---|---|---|
| `romakulichkin/dqi-reed-solomon-decoding-from-scratch` | Classical NumPy Berlekamp–Massey/Chien/Forney explainer; no quantum circuit generator | No eligible circuit resource estimate | Reject |
| `zongaobian/quantum-circuits-signed-digits-bm-psi-qrom` | Packages precomputed compiled components; no source search/build | Local projection `22.27911`, not a new Kaggle score or source-owned build | Reject |
| `avazaku/dqi-exact-42-and-arithmetic-full-verification` | Genuine source-owned build and verifier | `Q=1,895`, mean `T≈4.503M`, DQI bill `≈16.17T`; far above width and cost gates | Reject |
| `muchat007/895q-streamed-decoder-measured-node-choices` | Genuine source-level variant | `Q=895`, measured cost improvement only `0.072%`; no complete valid portfolio; inherited chemistry loader fails an arbitrary-target XOR audit | Reject |
| `toshiaki517/qcc-prv-h8-live-search-v3` | Real source code for H8 chemistry-loader search | Chemistry-only change; cannot close a DQI gap above `300B` | Reject for DQI gate |
| `varianceofx/vqcc-36-qubit-chemistry-refit`, `lestep/vqcc-hybrid-v36`, `maoxin123/qcc-33-328-36-qubit-invsqrt-at-60-566`, `mizeroluckygall/qcc-33-405-chem-loaders-t-repair`, `goodpjw2008/qcc-shorter-chemistry-loaders` | Chemistry or assembled public artifacts | Chemistry around `249,036,176.7794` or similarly small changes; no DQI reduction | Reject |
| `avazaku/gauge-amplitude-cycle-888-qubit-dqi` | Mostly chemistry optimization plus an upstream DQI | Chemistry gain around `3.53 ppm`; no new DQI algorithm | Reject |

The public idea ledger also leaves no priced route through H065, H139/H158,
or H195. H139/H158 scan-cell elimination is bounded below the required gate;
H195 remains unpriced and has no source-owned cleanup schedule. These are not
reasons to launch a private build.

## Decision

`CLOSED_NO_GO_PUBLIC_DQI_SOURCE_SCAN`. No eligible source-owned candidate is
near the gate. The only genuinely new full source build audited is much wider
and more expensive; the only near-width source variant saves `0.072%`, far
below the required roughly `18%` DQI reduction. Keep the retained source
baseline frozen. Reopen the build queue only after a new source-owned DQI
construction has a quantitative screen near `257.362B` at `Q<=900`.

See [receipt.json](receipt.json) and
[`evals/2026-12-02-exp119-public-dqi-source-scan.json`](../../evals/2026-12-02-exp119-public-dqi-source-scan.json).
