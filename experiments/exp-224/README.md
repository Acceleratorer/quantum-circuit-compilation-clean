# Exp-224 • Right-hand InvSqrt switch constraints

Run `python test_last.py` and then both `python last.py submission.zip ../exp-223-summary.json` and `python replay.py submission.zip ../exp-223-summary.json` with exp-208 and the actual [exp-223 records](../../evals/2026-12-20-exp223/summary.json) substituted for the arguments.

For each tight separated pair let D = A XOR B. To reduce rank by multiplying A on the right by I + uvᵀ, Au must belong to the image of D and vᵀ must equal hᵀD with hᵀAu = 1. Also vᵀu = 0. The known prefix already spans the image of D, so the restriction of v determines h on that image. This lets us add all the hᵀD equations to the simultaneous extension system. The conditions on Au are solved by considering the highest bit of u. Unknown column freedoms are nested as more maps become unspecified, so the freedom of the highest selected column contains all the others.

The test compares surviving (u,v) sets against enumeration of three-bit completions, including singular ones, on 120 seeded instances. Fourteen had solutions and 106 did not. This is a necessary test on tight edges only. It ignores slack edges, phase and invertibility of the completed maps.

Across the [12 unmodified profiles](../../evals/2026-12-20-exp224/profiles.jsonl), 15 of 126 profile and control combinations have no right-hand option, leaving 30,010 candidate triples counted across profiles. On [replay](../../evals/2026-12-20-exp224/replay.jsonl), six nonempty prefixes fail the right-hand test. All 11 nonempty prefixes already lack a next left-hand move, so the test has not demonstrated additional prefix pruning here. Profile 4 had an empty prefix. Other prefixes remain open. No archive submitted.
