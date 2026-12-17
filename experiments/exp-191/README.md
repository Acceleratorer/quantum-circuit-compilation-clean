# exp-191 — Kozy chemistry and Avazaku InvSqrt on V25

This portfolio keeps exp-188's byte-identical `e671ea68` DQI and 15
chemistry angle circuits. It uses Avazaku's `339c2325` InvSqrt and the
assignment-aware chemistry weights embedded in Kozykappa's public notebook.

- Source notebooks: [Kozykappa chemistry](https://www.kaggle.com/code/kozykappa/vqcc-33-63900-lb-chemistry-refit-1-073e-6), [Avazaku InvSqrt](https://www.kaggle.com/code/avazaku/gauge-prox-sign-copy-qrom), [V25 portfolio](https://www.kaggle.com/code/areebbb/qai-beyond-the-quantum-frontier-33-63900)
- ZIP SHA-256: `e34995d8de6c77d70fe6a43f6e616b967bdb6346ae2e03778e60f51dfe9b99ba`
- ZIP: 18 members, CRC PASS; only `invsqrt.kmb` and `dfthcsos/submission.npz` changed from exp-188
- Official chemistry verifier: PASS, cost **244110440.1842824**, 12,862 Toffolis, 405 qubits, 78,016 shots
- InvSqrt: `339c2325`, source-reported verifier cost approximately `60094.02181`; independent local run in progress
- DQI: unchanged `e671ea68` from Kaggle-completed exp-188
- Predicted local default-salt GM: approximately `33.63893298`, up `0.00000291` from exp-188 with the source-reported InvSqrt cost
- Kaggle ref: `59997928`; status `COMPLETE`; public score **33.63900**
- Top score at terminal leaderboard poll: **36.41418**

`build.py` reconstructs the chemistry table from literal notebook data,
without running its code, then packages the three public components. It needs
the pulled Kozykappa notebook, Aaron Flouro's public bundle, Avazaku's public
archive, and the V25 public archive as explicit inputs. The large ZIP stays
in local staging at `tmp/exp191_kozy_hybrid/submission.zip`. The NumPy NPZ
serialization hash differs from Kozykappa's Linux receipt; the checkpoint
content digest matches and the reconstructed table passes the official
chemistry verifier.

This is a public compiled-circuit portfolio. Its Kaggle score is a leaderboard
measurement, not evidence of source-owned prize eligibility.
