# December 22 public frontier

The [account score](../evals/2026-12-22-leaderboard.json) is 33.68499. The [exp-f175 portfolio](../experiments/exp-f175/results.json) projects to 33.68479268. Its full default inverse run supersedes the limited x ≤ 20,000 screen used by exp-f169 through exp-f171.

## Cost targets

To tie 36.97325 at the measured reference costs, the product of the three local costs must fall by 24.3796%. The following alternatives each hold the other two tasks fixed.

| Changed task | Current cost | Tie cost |
|---|---:|---:|
| Inverse | 59,855.50 | 45,262.95 |
| DQI | 304.972 billion | 230.621 billion |
| Chemistry | 244.110 million | 184.597 million |

Equal proportional cuts would require about 8.89% per task. All thresholds depend on the leaderboard snapshot.

## Next experiments

1. For chemistry, compare joint synthesis of the five most expensive loaders with the single-pass total of 3,220 Toffolis. Preserve all 1,219 addresses and the 128-qubit cap. A chemistry-only tie at fixed width and lambda would require roughly 1,652 loader Toffolis per pass because 6,422 Toffolis are outside the loaders.
2. For inverse, screen joint flag cleanup schedules with explicit measurement signs. Reject any schedule that fails at x=9 or exceeds tolerance at x=484 before expanding coverage. Exp-f176 rules out only isolated substitutions. Exp-f177 shows why classical constants must be propagated first.
3. Keep third-party ports separate from original builds. The [897-qubit port](../src/dqi/NOTICE) costs 422.346 billion, well above the current public DQI cost.

No submission was made from this archive. The [rebuild guide](../module/public-portfolio.md) records the public sources.
