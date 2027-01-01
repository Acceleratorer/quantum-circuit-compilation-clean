# 2027-01-01 — Exp-415/417 Q78 branch results

## Exp-415: selective p3/p4 decoder tails

Independent rerun passed on the 768-state BM corpus. The p3 stage decoded
4/4 targets, preserved 764/764 off-branch states exactly, used Q78/110 paid
Toffolis, and had zero phase flips. The p4 stage decoded 2/2 targets,
preserved 766/766 off-branch states exactly, used Q78/155 paid Toffolis,
and had zero phase flips. Both branches restored the four-symbol prefix
and cleared their added target wires.

Reproduce from the repository root:

    & '..\..\.venv\Scripts\python.exe' 'experiments\exp-415-selective-bm-decoder\selective_decoder.py'

This closes only the p3/p4 branch tails on the checked corpus. It does not
verify superpositions or arbitrary 78-bit inputs, and p0/p1/p2/full
composition remain open.

## Exp-417: p2 workspace audit

Independent rerun confirmed 648 p2 targets. The denominator is nonzero in
all 648 cases and every pivot formula matches Exp-406. The p2 target subset
has 28 zero wires, enough for target-only use, but only 11 wires are zero
across all 768 states. After reserving one globally clean selector, 10
remain, 17 short of Exp-411's 27-wire workspace. HMR is unconditional, so
the p2-only zero wires are unsafe while preserving off-branch identity.
No p2 circuit or phase/output claim was made.

Reproduce from the repository root:

    & '..\..\.venv\Scripts\python.exe' 'experiments\exp-417-p2-wrapper-workspace-audit\p2_workspace_audit.py'

Evidence: [Exp-415 report](../experiments/exp-415-selective-bm-decoder/README.md),
[Exp-415 receipt](../experiments/exp-415-selective-bm-decoder/result.json),
[Exp-417 report](../experiments/exp-417-p2-wrapper-workspace-audit/README.md), and
[Exp-417 receipt](../experiments/exp-417-p2-wrapper-workspace-audit/result.json).