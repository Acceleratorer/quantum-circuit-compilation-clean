# exp-172 — Apache refresh manifest screen

The refreshed Apache-2.0 circuit manifest contains 173 DQI, 166 inverse-square-root, and 585 chemistry entries. The lowest default-salt DQI is `5348a553dae0` at `305022187165.4885`, but its already completed Kaggle submission (`59718230`) scored `33.49827`, a private-salt regression. The next byte variants are also too close to the incumbent to justify a submission without a multi-salt pass.

The lowest chemistry entry is the incumbent Kaliden circuit (`45604eb24820…`) at `244111036.885797`. The lowest inverse-square-root entry is a byte variant (`1e3077c34b08`) with a tiny default-salt draw advantage; it is not a new mathematical circuit and needs private-salt screening.

**Decision:** no new archive and no new Kaggle submission. Keep the verified champion at `33.63199` and continue searching for a materially cheaper, salt-stable DQI.

Machine-readable details: [`evals/2026-12-12-exp172-apache-refresh-manifest-screen.json`](../../evals/2026-12-12-exp172-apache-refresh-manifest-screen.json).
