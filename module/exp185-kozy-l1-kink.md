# exp-185 component note

The Kozy refinement changes only the chemistry loader/table package. InvSqrt `eea0b104` and DQI `ecf0e293` are byte-identical to exp-184. The official local chemistry verifier reports `244110463.5413599`, compared with `244110463.5428461` for exp-184. The resulting geometric mean is `33.6390527183` locally.

This is a micro-optimization with no displayed Kaggle gain. It should be used as a controlled baseline for future chemistry search, not treated as evidence of a leaderboard jump.
