# Exp-303: Algebraic screen of the new InvSqrt source

The existing exact full-unitary cancellation and pair-merge templates were applied to the exp-302 source hash, separately from its verification. Both native and expanded-CSWAP variants retain 36 qubits and 1,564 static Toffolis. Neither merges a nonlinear pair. The simplifier removes 1,760 CX, 2,176 X and 192 CZ gates; the second variant also expands 60 CSWAP gates.

Neither variant offers a demonstrated scoring-resource gain. Neither rewritten hash is adopted, sent through expensive full verification, or submitted. Parent receipts do not validate a rewritten circuit. The existing cancellation and merge correctness suites passed; the archived [static summary](../../evals/2026-12-22-exp303/summary.json) records exact hashes and helper versions.
