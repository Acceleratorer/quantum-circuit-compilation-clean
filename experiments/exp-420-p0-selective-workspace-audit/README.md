# Exp-420: p0 selective-decoder workspace audit

This audit checks whether Exp-410's p0 BM-to-pivot stage can be composed
with Exp-406 while preserving the other 754 checked BM states.

## Reproduce

From the repository root:

    & '..\..\.venv\Scripts\python.exe' 'experiments\exp-420-p0-selective-workspace-audit\p0_selective_audit.py'

The script writes the measured result to result.json.

## Result

Exp-410's p0 stage passes on the 768-state corpus, and the p0 post-stage
signature added[24:30] == 000000 is unique across those states. Appending
Exp-406's full decoder decodes all 14 p0 targets and leaves their added wires
clean, but its unconditional HMR stream changes all 754 off-branch states
and causes 367 off-branch phase flips.

| Measurement | Result |
| --- | ---: |
| Checked BM states | 768 |
| p0 targets | 14 |
| p0 target round trips | 14/14 |
| Off-branch exact identity after unconditional decoder | 0/754 |
| Off-branch phase flips | 367 |
| Globally clean wires after the p0 stage | 11 |
| Clean wires after reserving one selector | 10 |
| Exp-411 controlled HMR workspace | 27 |
| Workspace shortfall | 17 |
| p0-target-only clean wires | 57 |
| Peak qubits / paid Toffolis | 78 / 4,127 |

The p0 targets have enough target-only clean wires, but those wires contain
data on other checked BM states. Exp-411's HMR wrapper runs measurement and
reset unconditionally, so it cannot borrow those wires while preserving
off-branch identity.

## Limits

This is a workspace and off-branch audit, not a p0 circuit. It blocks direct
reuse of Exp-411's 27-wire controlled HMR wrapper with the current 78-wire
register. It does not rule out a p0-specialized reversible decoder,
selector-aware HMR, or state compaction.

Evidence: [Exp-410](../exp-410-p0-bm-state-to-pivot-stage/README.md),
[Exp-411](../exp-411-controlled-hmr-feasibility/README.md), and the local
receipt in result.json.
