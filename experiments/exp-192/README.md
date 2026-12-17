# exp-192 — Dennis chemistry refit on the best V25 portfolio

This portfolio keeps exp-191's `339c2325` InvSqrt and `e671ea68` DQI, replacing
only the chemistry table with the verified output of Dennis's public refit
lab.

- Source: [Dennis refit lab](https://www.kaggle.com/code/dennis6886/qcc-verified-circuit-refit-lab)
- Kaggle ref: `60016021`; status `PENDING` at initial poll
- ZIP SHA-256: `8f9b34b7789504883c69eed7713995464e1a301bfcb4fcad7daf1108dd76135d`
- ZIP: 18 members; CRC PASS; only `dfthcsos/submission.npz` changed from exp-191
- Official chemistry verifier: **PASS**, cost `244110440.08199355`,
  `lambda_eff 46.86221640203289`, 12,862 Toffolis, 405 qubits, 78,016 shots
- InvSqrt: `339c2325`; DQI: `e671ea68`
- Projected default-salt GM: `33.6389329825`; the public score is determined by
  Kaggle's hidden verifier draw

The large archive stays outside Git under `tmp/exp192_dennis_hybrid/`.
