---
id: exp-158
title: Screen QCC Circuit Atlas December refresh
task: portfolio
date: 2026-12-07
status: closed_no_go_atlas_screen
---

# exp-158 - QCC Circuit Atlas screen

## Snapshot

The public Atlas archive `asteriospanoras/qcc-circuit-atlas` was downloaded and screened on 2026-12-07. It contains 117 DQI rows, including 107 rows with measured static metrics. The live public snapshot puts rank 1 at **35.36103** and our latest completed submission at **33.62521** (`59457888`).

## Candidate screen

The lowest measured 900-qubit rows were:

| Hash | Static Toffolis | Source | Result |
|---|---:|---|---|
| `bb9223cf385f` | 318,951 | `toshiaki517/qcc-dqi-salt-failure-campaign` | public verifier record about 305.033B; no gain over `0af13d330e75` |
| `b183c793b6b7` | 318,959 | `atakanaldemir/qcc-shared-products-and-controlled-refits` | public verifier record about 306.436B |
| `6faebf1cc1f0` | 318,961 | `toshiaki517/qcc-dqi-salt-failure-campaign` | local official verifier 305.0325B; already submitted as exp-156 and scored 33.62309 |
| `3fb3bafb43fe` | 318,962 | `alexchilton/33-62-lb-which-circuits-survive-private-salt` | verifier cost 306.423B; current public frontier lineage |

The Atlas also includes a 140-qubit row with 33,258 static Toffolis. Its width and circuit family are not a valid 890/900-qubit DQI replacement, so it is excluded from the portfolio screen.

The current 33.62521 archive uses DQI `0af13d330e75` (official verifier cost `305,026,837,208.251`), invsqrt `19ac00a3612d`, and the 244,258,684.731 chemistry table. The archive hash is recorded in the receipt.

## Decision

Close the Atlas queue. No Atlas candidate supplies a complete portfolio or a source-owned DQI near the **253.390B** tie gate. Do not submit another archive from this screen. Reopen only for a source-level algorithm with a measured verifier result near the gate or a complete portfolio that beats **33.62521**.
