# 2026-12-31 — exp-358 LightningV08 KMB rewrite screen

The pulled [LightningV08 notebook](https://www.kaggle.com/code/lightningv08/33-94229-15-loaders-6-fewer-toffolis)
reports 266 fewer peak Toffoli-like gates on a 900-qubit M15/M28/M15
compiled circuit. Its edits use two specific 19-block regions, 42-gate
multiplication patterns, reset history, and identified idle wires.

The pinned source generator expects output hash
`b3354f60e459dcebe67910363e96498f8bb0aa7f699bc016ef962015c3732fd6`, emits
897 qubits, and uses a different 34-head/17-pair-plus-tail layout with a
658-Toffoli jet. The pulled Kaggle kernel metadata has no explicit license
field. The tracked source has Apache-2.0 attribution and a design-lineage
caveat in `src/dqi/NOTICE`. No code was copied.

Even if all 266 static gates translated one-for-one to mean T, this is only
0.1225% of the 217,126 mean-T gate and about 0.0408% of the geometric-mean
score. Close the direct port; no generator build, verifier, or submission was
run.

See the [experiment](../experiments/exp-358-lightningv08-kmb-rewrite-screen/README.md)
and [structured receipt](../evals/2026-12-31-exp358-lightningv08-kmb-rewrite-screen.json).
