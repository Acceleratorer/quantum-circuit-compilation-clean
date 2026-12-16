# exp-186 — Positive-spectrum chemistry refit

This submission keeps the exp-185 InvSqrt and DQI circuits and replaces only the chemistry weights with the verified `varianceofx/vqcc-positive-spectrum-refit` result.

- Competition: `google-verifiable-quantum-circuit-compilation`
- Kaggle refs: `59958690` and repeat verification `59970531`
- Kaggle status: `COMPLETE`
- Public score: **33.63898**
- Predicted local verifier geometric mean: **33.6390527563**
- Archive SHA-256: `b2f310cb2a741fe598cc968686d31418862150d447a78855cf62598b8ec2000b`
- Archive checks: 18 members; `zip.testzip()` PASS
- InvSqrt: `eea0b104`, verified cost `60094.0316478`
- DQI: `ecf0e293`, verified cost `305001573287.28`, diagnostic failures `0 + 0`
- Chemistry: verified cost `244110462.7139651`, `lambda_eff 46.8622207467`
- Leaderboard snapshot (2026-12-16 12:10 UTC): rank **341 / 4,980**; rank 1 **36.40105**

The chemistry leg improves by about `0.8274` over exp-185. Kaggle still displays **33.63898** because the change is below the five-decimal public score resolution. Exp-186 is the current strict local champion and the completed submission to retain.

The repeat submission `59970531` also completed at **33.63898**, confirming the archive is accepted by Kaggle without changing the displayed score.

The 151 MiB submission ZIP remains outside Git. Source run evidence is retained locally at `tmp/new_variance/vqcc-positive-spectrum-refit.log`.
