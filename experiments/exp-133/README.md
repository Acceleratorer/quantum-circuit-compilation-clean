---
id: exp-133
title: Audit Cat with 2 Qubits public v17 portfolio
task: portfolio
date: 2026-12-02
status: closed_no_go_dqi_gate
result: public v17 portfolio is reproducible and verified, but its DQI remains 30.77% above the current rank-1 gate
tests: tests/test_exp133_public_portfolio.py
---

# exp-133 — Cat with 2 Qubits public portfolio audit

## Finding

The strongest public lead from the current rank-2 team is Syed Asad Ali's
Apache-2.0 `vqcc-own-circuit-portfolio` v17. The archive contains generators,
compiled members, verification receipts, and attribution notices. Its DQI is
officially recorded at `336,559,961,203.1761` with Q=890 and zero observed
value or phase errors. The current common-R rank-1 tie gate is
`257,362,135,701.191`; the portfolio is **30.77% above that gate**.

The other two verified components are also weaker than the current public
frontier: Invsqrt `72,440.3509518131` and chemistry
`295,006,518.9699476`. Replacing all three exp-132 members with this portfolio
would project about `28.75997`, below the existing public `33.40543` reference.
Replacing only the exp-132 DQI would project about `32.37701`.

## Evidence

| Component | Q | Verified score | Status |
|---|---:|---:|---|
| DQI | 890 | 336,559,961,203.1761 | PASS, 0 value / 0 phase errors |
| Invsqrt | 43 | 72,440.3509518131 | PASS |
| Chemistry | 427 | 295,006,518.9699476 | PASS |

Public source dataset: `dziyanavalenta/q2026-v156-submission` and
`syed3000/vqcc-own-circuit-portfolio`.

Local staging directory:
`kaggle/staging/exp-133-public-cat2`.

Recorded member hashes:

- `dqi.kmb`: `a31716fa3d8966fa3f44a852cabd7b4cc112cd7991ed5b6c4e9ff1df8b5f9fe2`
- `invsqrt.kmb`: `70fe5f79d56bd48cd8fc9602757a0520b4d11859967627906cccb3dec25b7692`
- `dfthcsos__submission.npz`: `07f81f5f31341785821c773483e7bbeb7b7b087512dd65dc8c38589285373dbf`

## Decision

`CLOSED_NO_GO_DQI_GATE`. Do not package or submit this portfolio. Keep its
source and attribution as a public benchmark. A new submission requires a
source-owned DQI at or below the gate, plus a fresh complete verifier receipt.
