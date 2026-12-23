# exp-189 — Local frontier and decoder source screen

Eight recent public submission archives were checked for member count, CRC,
component hashes, and any verifier-cost improvement over exp-186. The DQI
source tree was also screened for complete QV2, ACC1, D80, and dual-moment
decoder artifacts.

- Status: `closed_no_go_local_cost_gate`
- Exp-186 baseline: InvSqrt `60094.03164783273`, DQI
  `305001573287.28357`, chemistry `244110462.7139651`
- Distinct local component beating the baseline among these eight archives: none
- New complete source decoder beating DQI `ecf0e293`: none
- Submission from this screen: none

The latest Dennis chemistry candidate costs `244110463.4562183`; Kuto's
quadratic-flag table costs `244110463.5413599`; Kaliden's InvSqrt costs
`60094.03987735982`; and Liuzewen's DQI variant costs
`305003204795.2706`. Each is above the retained component cost. The V25
`e671ea68` decoder also has a higher local cost, although its exact source
portfolio reached `33.63900` publicly and was submitted separately as
exp-188.

Detailed local evidence remains under `tmp/research_frontier_local/` and
`tmp/research_dqi_engineering/`.

Subsequent Avazaku V27 chemistry evidence was found after this screen. Exp-190
verifies a lower chemistry cost; the conclusion here applies only to the eight
archives inspected for exp-189.
