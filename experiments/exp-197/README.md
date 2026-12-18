# exp-197: DQI cancellation screen

Date: 2026-12-18

This experiment reproduced Cosmorin's DQI rewrite against Kaliden V4. The rewrite replaced a 22-operation seven-control flag window with a four-operation direct form, then cancelled commuting equal CX pairs.

## Candidate

- Source DQI: `e24f98be90451fdf6f7a60732d029b47a27f02b6c07ff32382e66dc9e084a27e`
- Candidate DQI: `6c718bf4dc78dd4e605cab17e1fcea277a4d3354b8fb8741dc69d7946bb84820`
- CX cancellations: 2,915,180
- CCX cancellations: 0
- Candidate instructions: 129,132,106
- Candidate Toffoli-like maximum: 318,899
- Flag smoke tests: 32,768 shots, zero phase errors

## Gate decision

The candidate was rejected for leaderboard submission. Its reduced-shot official verifier run had mean Toffoli counts 316,097.21 and 316,092.37, while exp-196's verified DQI score is 304,980,703,516.56. The rewrite removes CX work but does not reduce the score-driving Toffoli count, so the exp-196 portfolio remains the best verified archive.

The candidate remains in `tmp/exp197_work/` for future work on reaction depth or a score-driving Toffoli reduction.
