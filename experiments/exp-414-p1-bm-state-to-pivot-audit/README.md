# Exp-414: p=1 inverse workspace audit

This audit checks whether Exp-411's measured 12-bit controlled inverse wrapper
can be used for the BM p=1 branch (`L=3, shift=1`):

```text
w = C3, a = last/w, r = C1, t = r^2, u = r^3+w, flags = 000
```

All 37 p=1 states in the 768-state corpus have `C3 != 0`. The width blocker is
the wrapper's scratch-clean requirement, not the denominator domain.

## Measured blocker

Exp-411 first succeeded with 27 clean work wires; 25 and 26 failed. Its
`ControlledBuilder.hmr` performs HMR on scratch after a selector-controlled
Fredkin transfer, including when the selector is false. The scratch must
therefore be clean on off-branch states too, or the HMR would erase BM data
and violate exact identity.

The p=1 target rows have 44 zero wires, but across all 768 checked BM states
only 11 wires are always zero. After reserving one globally clean selector
wire, 10 remain, 17 short of the measured 27-wire pool. A direct use of the
Exp-411 wrapper therefore cannot meet off-branch identity within the current
register without a selector-aware HMR design or a reversible compaction stage.

## Run

```powershell
& 'D:\Code\Kaggle\competitions\Google Quantum AI\.venv\Scripts\python.exe' experiments\exp-414-p1-bm-state-to-pivot-audit\p1_workspace_audit.py
```

This is a resource audit only. No p=1 circuit or phase/output claim is made.
