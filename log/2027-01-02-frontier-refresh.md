# 2027-01-02 frontier refresh

Captured at 07:33 UTC with Kaggle CLI. The public leaderboard has 6,258 ranked rows. Entangled Team remains first at 38.59177; AnhBaChaCu is 34.03634 at rank 1,056. The ZIP hash, member name and score counts are in [the leaderboard receipt](../evals/2027-01-02-live-leaderboard-073208Z.json).

## Public code checked

- [Areeb Ali's hidden-costs notebook](https://www.kaggle.com/code/areebbb/qai-hidden-costs-of-quantum-circuits-34-07063) audits a VQCC Carry On Reuse portfolio whose title reports 34.07063. Treat that figure as notebook-reported evidence until tied to an exact leaderboard row and archive.
- [Moran Zavdi's Carry On Reuse notebook](https://www.kaggle.com/code/moranzavdi/vqcc-carry-on-reuse) contains the public V40 portfolio build and verifier workflow.
- [Goodpjw's one-norm notebook](https://www.kaggle.com/code/goodpjw2008/qcc-past-the-one-norm-kink-lb-34-0706) describes another nearby portfolio.

The local V40 archive already cached at `tmp/carry-reuse-complete-20261231T140906Z/submission.zip` has SHA-256 `b74efcb254d18d4bdcf58de40f0c162146efa5fc9f87c5d6a7bf1a567329734e`. Its local receipt reports 34.033498 on the default panel and two value errors in 102,400 shots on `val-salt-1`, with `public_confirmed: false`. Do not treat this cached build as a stronger candidate or submit it unchanged. The current Areeb notebook is a newer public version; pin its exact export before applying its claims to a new candidate.

Exp-447's grouped-product check is recorded separately in [its experiment README](../experiments/exp-447-product-groups/README.md). No candidate from this refresh is ready to submit.
