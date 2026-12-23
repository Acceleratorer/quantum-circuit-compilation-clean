# Exp-255 — Exact InvSqrt product-pair merging

Tested exact two-to-one CCX/CCZ templates across conservatively commuting operations on the retained InvSqrt circuit. Both the native gate set and a variant expanding 54 CSWAPs into one CCX and two CX gates have **1,780 static Toffolis and 36 qubits**. No eligible product pair is found; neither variant justifies a new submission.

The templates merge two CCXs with the same control pair and different targets, two with a common control and common target, or two CCZs with two common controls. Each uses a CNOT sandwich around one remaining nonlinear gate. A new gate may move backward across at most 256 conservatively commuting instructions. The replacement is inserted before that intervening region; moving the older gate forward would require a different commutation check and is not done. Measurements, classical operations, explicit conditions and condition push/pop remain barriers, as in exp-254. Stable inherited conditions are preserved.

The test checks each template and an asymmetric backward-transport example on all 64 basis states with exact phases, rejects a blocked transport, and compares 60 random optimized six-qubit circuits (with and without CSWAP expansion) over all 64 states. These monomial circuits are determined by their basis action and phases. The algebraic identities, not sampling an arbitrary input subset, justify the rewrite rules.

The [static record](../../evals/2026-12-21-exp255/summary.json) includes hashes and per-pass counts. The native variant is byte-identical to exp-254's rewrite and therefore shares its limited-domain receipt by exact binary identity. The expanded variant has no native verification receipt; no further verification was justified for an equal-cost experimental artifact. This finite search does not establish circuit optimality or exclude other product decompositions.

```powershell
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-255/test_merge.py
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-255/merge.py tmp/exp249/invsqrt.kmb fresh_output
```

The only circuit opened is InvSqrt. The parent and its public source attribution are recorded in [exp-249](../exp-249/README.md); all binaries remain outside Git.
