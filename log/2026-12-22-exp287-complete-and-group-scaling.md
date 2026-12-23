# Exp-287 complete and fixed-loader Chemistry scaling

Kaggle confirms submission **60252445 COMPLETE at 33.68499** at 03:52:49 UTC, up 0.00380 from exp-279. The post-completion complete leaderboard download shows **378/5,384**, leader **36.97325**, excluding the rank-zero sample. The earlier predicted 33.6849877254 remains historical; the actual server result is authoritative. No repeat upload is made. Both local full 200,540,928-shot checks and the retained Chemistry native verification are already archived under their own scopes.

The next Chemistry probe preserves the angle table/loaders and one-body shift by rescaling group weights and inversely scaling native offsets. This changes the augmented Gram, so the fixed-Gram exclusion in exp-252 does not settle it. Exp-291's three SLSQP attempts return slight accuracy violations and accept no change. Actual baseline metrics remain identical. Exp-292 checks the linearized objective through a direct ellipsoid support solve rather than treating those solver failures as a proof.

Exp-292 completes with a hypothetical gain of only 1.47e-8 aggregate points and fails the strict official energy-gap floor, despite passing both error limits. It saves no candidate. Exp-293 includes the floor and computes independent scalar norm minima on necessary ellipsoid intervals: the whole positive group-scaling/inverse-offset class has relaxed aggregate upper bound 33.68775554 when the other components stay fixed. This numerical bound is not a formal proof or a general Chemistry bound; it changes the next action away from repeated group scaling.

The original Top 1 requirement remains unmet. Source, tests and numerical evidence are organized by experiment. No unverified Chemistry result is submitted.
