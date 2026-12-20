# Exp-222 • Joint ten-wire InvSqrt lane search

Run `python test_search.py submission.zip` and `python search.py submission.zip 12 400` with the exp-208 hybrid. The even and odd lane maps are identical after relabeling on the exp-221 partial domains. Each occupies ten wires in blocks A (2), B (4) and C (4). The baseline uses 14 switches per lane.

The pairwise integer lower bounds with the original controls are A 3, B 4, C 7, AB 7, AC 10, BC 11 and ABC 13. Any partition retaining an independent block needs at least 14, so saving a switch per lane requires mixing all three blocks in this model.

For each shorter domain, a reversible extension needs its next column outside its current span. Compare every such column to the next known column of each longer map. For every subset of longer maps, add the minimum total increase in difference ranks to the original pair demands. This gives 1,931 constraints including the original 55. These constraints assume a ten-dimensional reversible extension without extra workspace.

For a switch x ↦ x XOR u(v·x), enforce v·u = 0. On a tight separated pair of maps A,B, u must equal (A+B)y, and v must be orthogonal to A ker(A+B) with v·Ay = 1. On pairs with one unit of slack, disallow increases. The test compares this predicate against direct elimination on seeded small examples.

[Results](../../evals/2026-12-20-exp222/summary.json) record node count and depth per trial plus the longest prefix as (control mask, u, v). The search visited 4,633 nodes. One profile exhausted its moves after 233 nodes. Eleven reached the 400-node limit. The longest prefix was four switches. No complete route, phase check or submission resulted. These bounded searches do not establish infeasibility.
