# 2026-11-30 — Rithvik DQI source screen

The Apache-2.0 source in `rithvikredrouthu/qcc-milestone-generators` rebuilt
both documented DQI outputs byte for byte in a private Kaggle kernel. The
official verifier passed the first output with zero value and phase errors.

| output | Q | mean T | verifier score | errors |
|---|---:|---:|---:|---:|
| `dqi_175a61e31f5a.kmb` | 890 | 327,945.97 | 309,448,968,240.58 | 0 / 0 |
| `dqi_47480efbb7b9.kmb` | 890 | 327,802.75 | 310,734,391,504.25 | 1 / 0 |

The rank-1 score-equivalent gate at Q=890 was `255,910,393,601.11` in this
screen. The best source output missed it by `20.92%`, so no competition
submission was made.

Receipt: [`evals/2026-11-30-exp102-rithvik-dqi-source.json`](../evals/2026-11-30-exp102-rithvik-dqi-source.json).
