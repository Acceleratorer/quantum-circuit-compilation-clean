# December 23 portfolio comparison

Each row uses exp-175 chemistry. Every archive passed the 18-member checks. Scores are local projections.

| Inverse | DQI | GM | Evidence |
|---|---|---:|---|
| V6 | exp-171 | 33.68479 | [baseline](../experiments/exp-175/results.json) |
| R24 | exp-171 | 33.77880 | [control](../evals/2026-12-23-r24-fallback.json) |
| R24 | M15 | 33.79156 | [exp-182](../experiments/exp-182/results.json) |
| V11 | exp-171 | 33.81216 | [control](../evals/2026-12-23-v11-fallback.json) |
| V11 | M15 | 33.82494 | [exp-183](../experiments/exp-183/results.json) |

M15 adds 0.01278 with V11 fixed. The 1,024-shot screen lacked statistical power even with zero errors. After an early cancellation and a reboot, the restartable run completed 400 batches of 256 shots. The [latest account entry](../evals/2026-12-23-leaderboard.json) has a different ZIP prefix. No submission was made.
