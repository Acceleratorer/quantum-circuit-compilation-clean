---
id: exp-f219
title: Submit Areeb 33.88501 inverse replacement with retained M15
status: complete
task: portfolio
date: 2026-12-23
---

## Candidate

The Areeb kernel output `areebbb/qai-hidden-costs-of-quantum-circuits-33-88501` changes the inverse-square-root circuit and chemistry NPZ from exp-f212. DQI remains the verified M15 circuit and all chemistry loader streams remain unchanged.

| component | exp-f212 | Areeb candidate |
| --- | ---: | ---: |
| invsqrt cost | 59153.3413169 | 58867.6834875 |
| DQI cost | 304626614249.2581 | unchanged |
| chemistry cost | 244109794.9369 | 244109795.1810 |
| projected GM | 33.83033145 | 33.88500565 |

The candidate's own output reports full inverse verification at 200,540,928 shots and chemistry PASS. Archive and member hashes were checked before submission.

## Submission

- Archive: `tmp/latest_candidates/areeb/submission.zip`
- Archive SHA-256: `a25129df0132db72577ddbba416e45feb334d6022e93fb86030b8b964d229179`
- Inverse SHA-256: `469dd662a7d2662da7f806f0dc5a5ad8ed24f79ff3118f3f921f7f257f6b513b`
- DQI SHA-256: `a245d193675198e073675895a0bff2b2877d027625ad53ed8438a9f6113d5cb1`
- Kaggle ref: `60321813`

Kaggle completed submission `60321813` with public score **33.88501**. This matches the local projection `33.88500565349421` rounded to five decimals. It improves the previous official score 33.83037, but remains below the current rank-1 snapshot 37.02816. No private score was available in the CLI response.

> [Exp-f226](../exp-f226/README.md) confirmed that 14 loaders have arbitrary-word XOR counterexamples. Retain as a benchmark pending clarification.
