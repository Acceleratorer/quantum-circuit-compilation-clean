# 2027-01-01 — Exp-420 p0 selective-decoder audit

Exp-420 checks whether Exp-410's p0 stage can be followed by the full
Exp-406 decoder while preserving the other 754 checked BM states. The p0
post-stage signature added[24:30] = 000000 is unique in the 768-state corpus.
The target-only composition round-trips all 14 p0 states and clears target
added wires, but the unconditional decoder changes all 754 off-branch states
and flips phase on 367.

The controlled Exp-411 inverse wrapper needs 27 clean work wires. Only 11
wires are globally zero after the p0 stage; reserving one for the selector
leaves 10, 17 short. The 57 target-only clean wires are dirty off-branch,
so the unconditional HMR wrapper cannot safely borrow them.

| Measurement | Result |
| --- | ---: |
| Checked BM states | 768 |
| p0 target round trips | 14/14 |
| Off-branch exact identity after full Exp-406 | 0/754 |
| Off-branch phase flips | 367 |
| Globally clean wires after selector reservation | 10 |
| Exp-411 workspace requirement | 27 |
| Peak Q / paid Toffolis | 78 / 4,127 |

This bounds reuse of the current HMR wrapper; it does not rule out a
specialized reversible p0 tail, selector-aware HMR, or state compaction.

Reproduce from the repository root:

    & '..\..\.venv\Scripts\python.exe' 'experiments\exp-420-p0-selective-workspace-audit\p0_selective_audit.py'

Evidence: [Exp-420 report](../experiments/exp-420-p0-selective-workspace-audit/README.md)
and [receipt](../experiments/exp-420-p0-selective-workspace-audit/result.json).