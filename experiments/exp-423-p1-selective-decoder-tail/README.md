# Exp-423: p1 selective decoder tail

This experiment maps the 37 checked `L=3, shift=1` BM states directly to
their original four-symbol prefixes. It is a corpus-scoped reversible lookup;
it does not implement a formula for arbitrary p1 states.

## Result

- 37/37 p1 target states decode; all 731 off-branch states remain exact identity.
- All target added wires are clean; there are zero phase flips.
- Peak width is Q=78 with 3,058 static paid Toffolis.
- `result.json` records the circuit SHA-256; the generated KMB is local build output.

The tail uses two word bits that are zero across the full input corpus and all
target outputs as temporary marker and selector wires. Per-case source and
output signatures use 1–6 register bits and distinguish all 74 source/output
states. After the lookups, `added[24:28] == 0000` clears the branch marker; on
the checked corpus, every off-branch state has at least one of these four bits
set.

## Reproduce

From `tmp/github_publish` in PowerShell:

```powershell
& '..\..\.venv\Scripts\python.exe' experiments\exp-423-p1-selective-decoder-tail\p1_selective_tail.py
```

## Limits

Verification covers the 768 BM corpus basis states. The decoder is a finite
lookup derived from the 37 p1 rows in that corpus. It does not establish a
mapping for arbitrary 78-qubit inputs or coherent superpositions, and no
leaderboard score or Kaggle submission is claimed.
