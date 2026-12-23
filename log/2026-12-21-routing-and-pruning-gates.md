# InvSqrt routing and Chemistry pruning checkpoint

The retained Kaggle result is exp-258 submission **60222171**, COMPLETE at **33.67782**. No later candidate passed the required gates in this checkpoint, so no duplicate or invalid archive was submitted. Both independent local full InvSqrt runs completed PASS, each with 200,540,928 shots and the exact retained circuit hash. The latest archived leaderboard snapshot remains explicitly timestamped 15:22:08 UTC, rank 378/5,355; it is not a claim about later live rank.

Exp-265 bound the current route to its KMB and checked all legal x for three fixed measurement histories. Exp-266 searched 177,255 nodes for a 13-switch lane, with no solution in its 300-second budget. Exp-267's exact Boolean witnesses rule out the simple free Z/CZ output-boundary replacement of the interior guarded phases on the selected data and flag wires.

Chemistry exp-264's seven fixed-order selections fail unrestricted span gates. Group reassignment in exp-268 and exp-270 lowers those necessary floors to 19.44 and 17.48 mHa. Actual grouped-factor warm starts fail, and the stronger numerical grouped duals in exp-272/273 exclude these two selected dictionaries even after relaxing PSD and rank. The second exclusion is close to the threshold; its margin and floating numerical scope are retained in the evidence.

Exp-274 uses actual initial grouped tensor-error increments instead of unrestricted deletion gains. Its warm start reaches 80.54 mHa two-body error, an improvement over the earlier starts but still invalid. It does not establish a universal exclusion for that selection or a resource saving.

Sources, tests and small JSON receipts are separated by experiment; generated NPZs, large witnesses and archives remain outside Git. Detailed evidence and future gates are linked from the [milestone](../milestone/2026-12-21-chemistry-invsqrt-next-gates.md). The Top 1 objective remains incomplete and active.
