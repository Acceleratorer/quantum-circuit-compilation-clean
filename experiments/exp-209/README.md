# Exp-209 • Carry reuse counterexamples

Use `python experiments/exp-209/carry_witnesses.py path/to/submission.zip` with the [exp-208 hybrid](../exp-208/README.md) or its Areeb donor. The script checks the InvSqrt hash, uses native Kickmix on two circuit prefixes, and reports [violations](../../evals/2026-12-20-exp209/summary.json) for x = 1 through 65,536.

Two proposed short cuts fail on small inputs. Indices are zero-based KMX instructions, with the state sampled immediately before the listed instruction.

| Cut | Proposed identity | Counterexamples in the checked interval |
|---|---|---|
| 30629 | q29 is free to hold a carry from q35 until 30658 | q29 is set for x = 1 through 63 |
| 35327 | q31 equals q25 AND (NOT q10) AND (NOT q11) | x = 1, 2, 3 |

The second value would be used after a conditional measurement. Random coverage can miss the affected branch even when the input appears once. Include repeated shots of x = 1 through 64 when screening carry substitutions. A future proposal would have to preserve the exceptional values and account for the cost of doing so. No archive was submitted for this experiment.
