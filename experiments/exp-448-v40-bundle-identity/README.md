# Exp-448 · V40 bundle identity

This reconciliation checks whether the pending V40 submission adds a new portfolio beyond the latest public Goodpjw output.

## Exact archive comparison

The local V40 archive has SHA-256 `e49888f4c5826375af109ef87a877e23977fb42fd0e563c750d81508c079a924`. The downloaded Goodpjw output archive has SHA-256 `001363b18e72a149d91073ac0dd70af5ec0b252e149c7db011ea552be7f59dbe`. The ZIP container hashes differ, but the archives have the same 18 member names and all 18 uncompressed member SHA-256 hashes match. The public sources are [Moran's VQCC Carry On Reuse notebook](https://www.kaggle.com/code/moranzavdi/vqcc-carry-on-reuse) and [Goodpjw's one-norm notebook](https://www.kaggle.com/code/goodpjw2008/qcc-past-the-one-norm-kink-lb-34-0706). Exact member hashes are listed in the [receipt](../../evals/2027-01-02-exp448-v40-reconciliation.json).

V40's local receipt reports a score of 34.0705384. All three default task verifiers pass, and DQI has zero value or phase errors on `val-salt-1` and `val-salt-2`. Kaggle lists Goodpjw ref 60856815 and V40 ref 60858121 as COMPLETE at 34.07063. Kaggle does not expose a server-side archive hash, so the exact bytes of ref 60856815 cannot be independently confirmed from its submission row.

The 2027-01-02 09:23 UTC leaderboard snapshot places AnhBaChaCu at 34.07063, rank 594 of 6,266; the leader is 38.59177. This archive check found no distinct score improvement, so no repeat V40 submission was made. The [receipt](../../evals/2027-01-02-exp448-v40-reconciliation.json) records hashes, status, and the score-equivalent DQI tie gate.

## Reproduce the member check

With both downloaded archives present at the paths in the receipt, hash each non-directory ZIP member after decompression and compare by member name. Comparing only the outer ZIP hashes is insufficient because ZIP metadata and compression can differ while member contents remain identical.
