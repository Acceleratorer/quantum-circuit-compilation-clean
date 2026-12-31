# Exp-350: C43 Joint-7 DQI replacement

Exp-350 replaces only `dqi.kmb` in the exp-348 archive. The 18-member candidate ZIP passed its CRC check and hashes to `147ed1b9b0c3851dfbddf62810946361a2aa5027828e4e0569fd386d85541690`. The replacement DQI member is `cd2ff5ab58a6807d7d9c86cbd1884e65bd9e8a5074a3bdeb2963d44fe189fd41`; the other 17 members match exp-348.

The source is Atakan Aldemir's public [C43 native compiler notebook](https://www.kaggle.com/code/atakanaldemir/qcc-gap-3-residue-repair-and-c43-native-compiler), released under Apache-2.0. Its official DQI verifier output includes two 102,400-shot runs, both with zero value and phase errors. The notebook does not establish correctness for all possible inputs.

This is a public compiled-circuit leaderboard probe. The DQI member has not been reproduced from a generator integrated into the tracked repo, so exp-350 is not classified as source-owned or prize-ready evidence.

The public C43 manifest records a 48-draw expected cost of `305,017,342,366.90137`, about `9,047,876.35` below the exp-348 DQI comparator's `305,026,390,243.2541`. That same manifest reports a `0.520833` failure-draw rate. The available files do not include raw per-salt receipts for those 48 draws, so this is an aggregate estimate, not independent verification. It implies an estimated score gain of about `0.0003235` over exp-348; it is not a Kaggle score.

Kaggle submission **60762967** completed at **33.98149**, which is `0.05163` below the exp-348 parent score `34.03312` and `0.05194` below the team's ref **60762741** at **34.03343**. This public DQI probe did not improve the leaderboard. The 48-draw expected-cost estimate was slightly below the pinned comparator, but the scored draw returned a worse portfolio result.

At the 2026-12-31 09:38:18 UTC public leaderboard snapshot, AnhBaChaCu was **598 / 6,147** at `34.03343`; the leader had `38.57265`. The snapshot record is in [`leaderboard-after-exp350.json`](../../evals/2026-12-31-exp350/leaderboard-after-exp350.json). The complete hashes, source runs, and estimate limits are in [`candidate.json`](../../evals/2026-12-31-exp350/candidate.json).
