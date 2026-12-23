# Exp-309: Chemistry coefficients in the new public outputs

Only the Chemistry members of the two exp-306 source ZIPs are extracted. Both contain exactly the same fifteen loader hashes as the independently verified retained family: 3,220 static Toffolis per pass, maximum 128 loader qubits. Angle words, tree, vector shape and fixed-shift fields match; W and H2_I differ. Loader identity and the decoded-word contract are checked explicitly, rather than inferred from U alone.

The unchanged official coefficient evaluator, fixed reference integrals and fixed symmetry shifts evaluate both new factorizations. Recomputed resources match the retained full native receipt exactly. Simulations are not repeated because the loader bytes are identical; this is an official coefficient calculation with reused, explicitly identified native resource evidence, not a fresh 78,016-shot receipt.

| Source | Official coefficient cost with identical retained resources | Conditional aggregate gain from 33.68499 |
|---|---:|---:|
| KozyKappa Q33/Lean Chemistry | 244109794.93905452 | 0.00000347154 |
| sssskilo V11 | 244109870.14289638 | 0.00000001239 |

Both pass the official accuracy/domain/floor gates. Both projected gains are below half of one displayed score unit. This does not prove rounding could never change, but neither warrants a separate quota-consuming submission. Exp-308 preserves the independently verified incumbent Chemistry.

The [small records](../../evals/2026-12-22-exp309/) include source/circuit/NPZ hashes, all coefficient metrics, exact resource equality and the scope of reused evidence. No notebook algorithm cell or other problem-family circuit is inspected.
