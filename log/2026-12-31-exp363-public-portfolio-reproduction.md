# 2026-12-31 — exp-363 public portfolio reproduction

Downloaded the 18-member public Mizeroluckygall v53 output. The archive is
93,271,117 bytes with SHA-256
`733a0ef8570d3c4b8b95dc46fc486fb213aa4b7ee80628807ac121ca17340f22`; its
CRC check passed. The Katsudonchan ledger records the same archive prefix at
public ref 60767353, score 34.03347. The archive components are InvSqrt
`54879dd2`, DQI `0442e3c9`, and Chemistry `31f132eb`; the upstream receipt
reports all three official verifiers PASS, with zero DQI errors on 102,400
shots. That DQI salt check does not establish private-salt robustness.

Submitted the exact archive as Kaggle ref **60772056** with its Apache-2.0
source lineage in the description. The initial poll returned `PENDING`, so no
new score is yet claimed. See the [experiment](../experiments/exp-363-public-portfolio-reproduction/README.md)
and [receipt](../evals/2026-12-31-exp363-public-portfolio-reproduction.json).
