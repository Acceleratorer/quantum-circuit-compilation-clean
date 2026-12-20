# Exp-238 • Monotone discrete edits with fixed code bits

Run with exp-208, the exp-216 44-column weights and two OpenBLAS threads.

```
python test_greedy.py
python discrete.py submission.zip verifiers/dfthcsos exp216.npz edited.npz 3
python ../exp-217/refit.py submission.zip verifiers/dfthcsos edited.npz refit.npz
python audit.py submission.zip verifiers/dfthcsos edited.npz refit.npz audit.json
```

This search acts directly on seven-bit words. It permits steps of four modulo 128 while requiring the top two bits to stay fixed. Bits 0, 1, 5 and 6 therefore match the incumbent table throughout. Those bits participate in the mixed-output relations described in exp-212. One-body rows remain unchanged. This preserves selected code constraints, without asserting a loader gate cost.

At fixed weights a leaf edit changes X by an outer product. Use the exp-217 exact residual-change formula and its Frobenius bound to screen every permitted one-step edit. Then traverse the initially improving candidates in order, recomputing each cost against the current residual. Retain only decreases below -1e-15 in squared error. Each angle entry is edited at most once per sweep, and later sweeps rescreen the updated table. The full reconstructed residual is checked at every sweep boundary.

The [three-sweep record](../../evals/2026-12-20-exp238/summary.json) accepts 183, 79 and 29 edits, producing 264 changed entries. Error decreases from 20.545881 mHa to 20.540905 mHa. A subsequent 600-sweep weight refit reaches 20.539380 mHa, still above the 20 mHa gate. These bounded sweeps do not establish a local or global optimum.

The small tests compare the exact rank update with a directly reconstructed target and confirm rejection of a beneficial move that would cross the protected bit boundary. The separate official word evaluator checks the final refit's error. The [audit](../../evals/2026-12-20-exp238/audit.json) also checks protected bits. Both the per-slot ranks and joint rank match the parent, with total 385, compared with 517 for the rounded continuous fit in exp-237. This measures retained table structure and does not establish a loader gate count. Offsets and one-body reconstruction remain unoptimized, as in exp-237.

The goal of this experiment is to test discrete accuracy changes while retaining the incumbent code relations. No loaders or submission archive were produced. Weight and angle artifacts remain outside Git.
