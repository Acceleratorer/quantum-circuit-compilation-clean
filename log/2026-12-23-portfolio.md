# December 23 portfolio comparison

Each row uses exp-f175 chemistry. Every archive passed the 18-member checks. Scores are local projections.

| Inverse | DQI | GM | Evidence |
|---|---|---:|---|
| V6 | exp-f171 | 33.68479 | [baseline](../experiments/exp-f175/results.json) |
| R24 | exp-f171 | 33.77880 | [control](../evals/2026-12-23-r24-fallback.json) |
| R24 | M15 | 33.79156 | [exp-f182](../experiments/exp-f182/results.json) |
| V11 | exp-f171 | 33.81216 | [control](../evals/2026-12-23-v11-fallback.json) |
| V11 | M15 | 33.82494 | [exp-f183](../experiments/exp-f183/results.json) |

M15 adds 0.01278 with V11 fixed. The 1,024-shot screen lacked statistical power even with zero errors. After an early cancellation and a reboot, the restartable run completed 400 batches of 256 shots. The [latest account entry](../evals/2026-12-23-leaderboard.json) has a different ZIP prefix. No submission was made.

## Follow-up compiler screens

[Exp-f184](../experiments/exp-f184/README.md) measured a 60-wire scratch peak using unconditional resets. The input floor is 840. [Exp-f185](../experiments/exp-f185/README.md) found zero matching commuting nonlinear pairs under its conservative barriers. Keep exp-f183 unchanged. Focus future rewrites on combining distinct products or changing the schedule.

## Complemented V11

[Exp-f186](../experiments/exp-f186/README.md) found no direct shared-product substitutions. [Exp-f187](../experiments/exp-f187/README.md) found negligible room for conventional angle changes. [Exp-f188](../experiments/exp-f188/README.md) changed the constant phase using complemented bits and refitted all 33 angles. The [comparison](../evals/2026-12-23-exp188.json) shows 17 files unchanged and GM rising from 33.82494 to **33.83033**. The official inverse verifier passed 200,540,928 shots. The default M15 and chemistry reports were reused by digest.
