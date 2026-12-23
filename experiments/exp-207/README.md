# Exp-207 • Idle InvSqrt wires

Run `python experiments/exp-207/idle_width.py path/to/submission.zip` on the exact [exp-205](../exp-205/README.md) archive. [Recorded output](../../evals/2026-12-20-exp207/summary.json) uses zero-based KMX indices with exclusive ends.

Kickmix gives eight distinct codes on q28, q32 and q33 for inputs 64 × 4^j with j from 0 through 7. The remaining 33 wires agree across these inputs at each of the four boundaries. A fixed reversible encoding confined to those three idle wires therefore needs all three bits.

Expanding the group to every untouched wire also fails for the spans [6550, 7302) and [11625, 12065). The sampled 12-wire groups contained 2,352 and 2,231 distinct states respectively. Eleven bits can hold only 2,048. These are lower bounds for a fixed encoding without side information. Shorter schedules, using active wires, or changing normalization remain open.

At 35 qubits the additional cost must stay below 47.665 mean Toffoli equivalents to improve on the 36-qubit parent. With unchanged gate cost, the projected overall score would be 33.96452.
