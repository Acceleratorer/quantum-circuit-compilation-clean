# exp-203: exp-198 zero-failure DQI plus exp-202 chemistry

Date: 2026-12-18

This hybrid keeps the verified exp-198 DQI decoder (`16df213c…`) and exp-202's InvSqrt and constrained chemistry refit. The DQI component has two official 102,400-shot zero-error receipts, with scores `304976967953.1518` and `304974183798.0585`; it is materially safer than exp-201's one-value-error DQI receipt.

## Archive

- Path: `tmp/cand_exp203_dqi198_chem202/submission.zip`
- SHA-256: `72cd2b877f49b94a4ced046f18586edb9587405818506d08ac83e1a0c1d1a938`
- Members: `18`; ZIP CRC: `PASS`
- DQI: `16df213c902d7e8d36fea9ea3435459aa7a181e3c83b9402dd0f7e82dff274d6`
- InvSqrt: `f926b359206ae809acbf7fd62ea7c4f178004359bb5292421210dd84182d5452`
- Chemistry table: `0dcd8740fc245032e37ae88d4412994bc8d9c2b4135a646e22fb4536bbc965e6`

## Verification

- DQI source receipt: official PASS, `102400` shots, `0` value errors, `0` phase errors.
- Chemistry receipt: official PASS, `78016` verified shots, score `244110076.88692507`.
- InvSqrt receipt: official PASS, score `60076.02695518964`.
- Projected local geometric mean: `33.643335394272746` using the recorded exp-201 baseline and the verified component costs.

## Kaggle

No submission ref yet. The 2026-12-18 account limit was exhausted (`0` remaining), so this archive is staged for the next quota window. A public score is not claimed until Kaggle measures it.
