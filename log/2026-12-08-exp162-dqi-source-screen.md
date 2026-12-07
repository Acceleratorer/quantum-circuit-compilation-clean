# 2026-12-08 — exp-162 DQI source screen

The late public-source sweep checked two newly visible DQI datasets, one
private-circuit archive, and one chemistry kernel. The two DQI datasets point
to the known `3c03fa53...` Q=889/T=384,003 line. The private-circuit DQI was
downloaded and hashed, but it has no published verifier cost to justify a
submission. The chemistry kernel is 102.7 worse than the retained chemistry
cost.

The qv2 direct-Bezout source map is algebraically exact on 300/300 cases in
both Cauchy and triangular modes. The triangular route is priced at 10,500
unit products plus 44,100 cross products over 300 cases, which rules it out as
a competitive drop-in scan without a new in-place implementation.

The expanded source tree's engineering64 candidate reports Q=889 and static
T=342,128, but marks itself `BUILT_UNVERIFIED_POST_C5_FIXED_CANDIDATE` and
requires external equivalence and official verifier gates. It is above the
approximately 319k-Toffoli frontier and far above the 259.226B cost gate.

The notebook titled `rishabhbafnaiiitd/quantum-circuit-compilation-rank-1-breakthrough`
was audited as a negative control. Its DQI archive hashes to
`4e9b50b1ee34b3eaf2b7f394873c2dd3dad4cddbdd1f12a348b4323b5eb41771`, with
Q=892, mean T=`395,308.2494140625`, and cost
`374,690,183,327.0319`. It has zero observed value/phase errors, but is a
large cost regression; the notebook's execution log does not establish its
rank-1 title.

Decision: retain submission `59457888`; no Kaggle submission spent.

