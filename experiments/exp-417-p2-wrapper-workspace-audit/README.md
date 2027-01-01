# Exp-417: p=2 wrapper workspace audit

This audit checks whether the Exp-411 controlled inverse-stream wrapper can
provide the division needed by the p=2 pivot-code map while leaving all
off-branch BM states unchanged.

The 768-state corpus contains 648 p=2 states (L=2, shift=2) and 120
off-branch states. The p=2 denominator

    q = C2 + (C1 + B1) * B1

is nonzero in all 648 targets, and the direct p=2 formula matches Exp-406's
pivot-code output in every target. Those outputs are all distinct.

The wrapper needs 27 clean workspace wires. The p=2 subset has 28 clean
wires, so target-only workspace could fit after reserving one selector.
Across the full corpus, only 11 wires are always zero. Reserving one globally
clean selector leaves 10 wires, 17 short of the wrapper requirement. Because
Exp-411's HMR is unconditional, using target-only clean wires would measure
and reset off-branch BM data. This blocks direct reuse of that wrapper under
the current interface; it does not rule out a selector-aware HMR design or
reversible compaction.

No p=2 circuit was emitted, so this audit makes no Q, output, phase, or
off-branch identity claim for a p=2 stage.

## Reproduce

From the repository root:

    & '..\..\.venv\Scripts\python.exe' 'experiments\exp-417-p2-wrapper-workspace-audit\p2_workspace_audit.py'

The machine-readable measurements are in [result.json](result.json).
