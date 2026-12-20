# Exp-240 — Verified public Chemistry coefficient improvement

Source: Alex Chilton's [Which circuits survive private salt?](https://www.kaggle.com/code/alexchilton/33-65-lb-which-circuits-survive-private-salt), version 126. Its description attributes the Chemistry update, prefix `af0800a5`, to varianceofx. The downloaded notebook was inspected as data; its code was not executed.

The archive audit streams all 18 ZIP members through CRC and SHA-256 checks against exp-208. Only `dfthcsos/submission.npz` differs, with changes to `W` and `H2_I`; angle words and tree edges match. All other 17 members are byte-identical.

```text
python ../exp-235/audit.py parent.zip candidate.zip verifiers/dfthcsos
python verify_candidate.py candidate.zip audit.json verifiers/dfthcsos verified
```

Save the first command's JSON output as `audit.json`. The full official Chemistry verifier passes 78,016 shots at default salt. Chemistry cost decreases from 244110051.09578738 to 244110047.1322686, with 12,862 Toffolis, 405 qubits and 15 circuits. Both accuracy errors are just below 0.020 Ha. This is a tiny coefficient improvement, with projected aggregate score 33.6487601821139; it does not imply a visible leaderboard improvement. A private-salt verification was not performed here.

The [audit](../../evals/2026-12-20-exp240/audit.json) records the archive/member hashes, changed arrays and metrics. The [full official receipt](../../evals/2026-12-20-exp240/full.json) records native verification. Kaggle accepted submission **60177663** on 2026-12-20 and completed evaluation at **33.64876**, as the [status snapshot](../../evals/2026-12-20-exp240/submission.json) confirms. This matches the previous displayed score and used the last daily submission slot. The earlier [leaderboard snapshot](../../evals/2026-12-20-exp240/leaderboard.json) shows the retained score of 33.64876 at rank 428 of 5,311, with the leader at 36.97325. Large downloaded artifacts remain outside Git.
