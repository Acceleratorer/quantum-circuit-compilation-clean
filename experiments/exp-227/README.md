# Exp-227 • Chemistry architecture budgets for the leaderboard target

Run `python budgets.py verifiers/dfthcsos submission.zip` with the official verifier data and exp-208. The result uses `heuristic_costs` directly and checks that the parent reproduces 405 qubits, 6,422 heuristic Toffolis and its recorded cost. It enumerates 2,212 shapes with R from 4 through 32, seven B values from 31 through 127 and R*C from 290 through 450. The necessary spectral rank cutoff of 290 comes from exp-210. It does not establish feasibility above that cutoff.

Holding the other two components fixed, improving 33.64876 to 36.97325 requires chemistry cost below 184,005,147.83. Assume lambda_eff remains 46.86214172781673, word width seven, five persistent word registers and loader temporary workspace below the heuristic workspace. Each row reports the maximum integral loader CCX count per pass that strictly beats that target. The script does not estimate the actual loader count of an unfitted shape.

The parent 9*127*45 needs at most 1,636 CCX per pass, compared with the actual 3,220. The BLTC research tile 22*63*19 needs at most 2,718. At 3,220 its projected aggregate score is 35.82847. A shape 7*47*42 would project 36.97001 at the same lambda and loader count, but its factorization and loaders have not been constructed or checked. These figures are conditional resource prices, and cannot be treated as achievable scores.

For the unchanged angle table, the sum of the 15 mixed-difference ranks and their joint rank both equal 385, including the partial final bank. The calculation was independently cross-checked against the BLTC `order_check` routine. Telescoping implies that the sum of these ranks cannot fall below the joint rank under column reordering. Thus ordering alone cannot improve this particular rank measure. It could still change synthesis cost within a rank class.

[Recorded results](../../evals/2026-12-20-exp227/summary.json) are a resource screen. No candidate archive was produced.

Dennis's public coefficient-audit notebook was also checked during this experiment. Kaggle reported `KernelWorkerStatus.RUNNING` on both polls, and its output download returned no files. No new coefficients or verification results from that run were available for comparison. This is an external job, separate from the completed resource screen.
