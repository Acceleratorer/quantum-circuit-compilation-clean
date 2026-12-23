# Exp-259 — Pair-merge screen on the new InvSqrt

Reused [exp-255's tested exact rewrite pass](../exp-255/README.md) on the new public InvSqrt SHA `41ac27107e5494356d00fc8f5533ee6ef4729b0d3546183e10b5016c8806f18b`, integrated in exp-258.

Neither the native gate set nor expansion of 54 CSWAPs reveals an eligible CCX/CCZ pair under the conservative commutation/window rules. Both remain at **1,621 static Toffolis and 36 qubits**. The native pass removes 2,834 X and 1,838 CX gates, but this does not establish a score improvement. The expanded pass removes 22 additional CX gates after expansion; nonlinear counts remain unchanged.

The [record](../../evals/2026-12-21-exp259/summary.json) preserves source/output hashes and all rewrite counts. Existing exact-basis/phase tests cover the reused implementation; no new rewrite rule is introduced. These equal-resource artifacts receive no native PASS claim and are not submitted. The unchanged public-source candidate remains the retained exp-258 submission, now confirmed at 33.67782.

```powershell
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-255/merge.py tmp/exp258/inputs/invsqrt.kmb fresh_output
```
