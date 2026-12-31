# Exp-404 — BM branch composition audit

## Result

The seven Q78 receipts do not yet compose into a complete reversible map. Each circuit is a standalone 78-qubit circuit whose input is the original 48-bit four-symbol prefix. Source inspection confirms that all seven rebuild the pivot-ratio encoding. Appending those full circuits would feed a packed BM output into another encoder that expects raw symbols.

The p=0, q!=0 circuit also has no safe q=0 extension. It calls `divide_in_place` with q as the denominator and streams `inverse(q)` without a branch guard. Exp-401 only verified q!=0.

## Reproduced off-branch probe

`composition_audit.py` ran Exp-401 on raw `(1,1,1,1)`. Its pivot code has p=0, q=0, w=0, outside Exp-401's promise. The all-domain pivot-code result would be words `(1,1,1,1)`, flags `000`, and otherwise-clean added bits. The branch circuit returned words `(1,0,0,0)` with added bits 0, 25, and 28 set. The circuit therefore cannot serve as a clean off-branch extension for the other six branches.

The probe is one deterministic counterexample. It establishes the missing off-branch contract; it does not prove an impossibility theorem for a newly designed circuit.

## Existing branch receipts

| Branch | Peak qubits | Static paid Toffolis |
| --- | ---: | ---: |
| p=0, q=0, w=0 | 78 | 803 |
| p=0, q=0, w!=0 | 78 | 1,681 |
| p=0, q!=0 | 78 | 1,308 |
| p=1 | 78 | 719 |
| p=2 | 78 | 684 |
| p=3 | 78 | 717 |
| p=4 | 78 | 693 |

These are standalone branch measurements from Exp-393 and Exp-401. They are not composite resources.

## Next decomposition

1. Build the all-domain pivot-ratio prefix once.
2. Extract branch suffixes and dispatch with selectors that are mutually exclusive and reversible. Clear each selector using unchanged source bits or a uniquely identifying output marker.
3. Merge the three p=0 handlers so q and w are derived once.
4. Give the p=0, q!=0 divider a reversible q=0-safe extension, or build a controlled-divider schedule with a measured Q78 workspace peak.
5. Verify every branch class, all off-branch output bits, round trips, and phase before calling the result a complete encoder.

## Reproduction

From the repository worktree:

```powershell
& ..\..\.venv\Scripts\python.exe experiments\exp-404-bm-branch-composition\composition_audit.py
```

The measured receipt is in [result.json](result.json). No composite circuit, submission, commit, or push is included in this experiment.
