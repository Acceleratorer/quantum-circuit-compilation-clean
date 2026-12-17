# exp-190 — Avazaku V27 chemistry hybrid

Retain exp-186's `eea0b104` InvSqrt and `ecf0e293` DQI, replacing only
`dfthcsos/submission.npz` with the public Apache-2.0 Avazaku V27 refit from
[`avazaku/gauge-prox-sign-copy-qrom`](https://www.kaggle.com/code/avazaku/gauge-prox-sign-copy-qrom).

- Status: `verified_no_submit`
- Hybrid ZIP SHA-256: `762309cae137d8b5172f8d4adb2175044d82afe36c24af80328de306912e6c6e`
- ZIP: 18 members; CRC PASS; only the chemistry NPZ member changed
- Official chemistry verifier: PASS, cost `244110462.30828372`,
  `lambda_eff 46.86222066884434`, 12,862 Toffolis, 405 qubits, 78,016 shots
- Exp-186 chemistry cost: `244110462.7139651`; saving `0.40568138`
- Predicted local geometric mean: `33.6390527749`, about `0.0000000186`
  above exp-186
- Kaggle submission: none; projected gain is below its five-decimal public
  score resolution

The archive and build receipt are staged locally under
`tmp/exp190_avazaku_hybrid/`; the 151 MiB ZIP stays outside Git. Exp-188
remains our best displayed Kaggle result at **33.63900**. Exp-190 is the
strict local-cost champion, with no claim of a higher Kaggle score.
