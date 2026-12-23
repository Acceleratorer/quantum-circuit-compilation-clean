# exp-185 — Chemistry L1-kink refinement

This submission keeps the exp-184 InvSqrt and DQI circuits and replaces only the chemistry table with the verified Kozy L1-kink refinement.

- Competition: `google-verifiable-quantum-circuit-compilation`
- Kaggle ref: `59938226`
- Kaggle status: `COMPLETE`
- Public score: **33.63898**
- Local verifier geometric mean: **33.6390527183**
- Archive SHA-256: `c66b92db3b7675c01110b1dd6dd6a5b8fdad7a30509f710446fc1e71c730ead6`
- Archive checks: 18 members; `zip.testzip()` PASS
- InvSqrt: `eea0b104`, verified cost `60094.0316478`
- DQI: `ecf0e293`, verified cost `305001573287.28`, failed shots `0 + 0`
- Chemistry: verified cost `244110463.5413599`
- Leaderboard snapshot (2026-12-16 02:46 UTC): rank **317 / 4,947**; rank 1 **36.40105**

The chemistry refinement improved the local cost by about `0.00149` versus exp-184, below Kaggle's displayed five-decimal score resolution. Kaggle confirmed the same public score, so exp-185 is a verifier-level tie with exp-184 rather than a leaderboard improvement.

The 192 MiB submission ZIP remains outside Git. The full run output is retained locally at `tmp/lead_kozy63898/vqcc-33-63898-lb-l1-kink-refinement-6-83e-11.log`.
