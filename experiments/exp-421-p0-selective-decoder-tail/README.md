# Exp-421: p0 selective decoder tail

Exp-421 composes the reversible p0 stage from Exp-410 with a specialized
decoder tail. The tail maps the 14 checked p0 states back to their original
prefixes and preserves all other checked BM states exactly.

## Result

- 768 BM states checked: 256 embedded GF(4) prefixes and 512 GF(2^12)
  prefixes.
- 14/14 p0 targets decode; all 754 off-branch states remain exact identity.
- 0 phase flips; peak width Q=78.
- 4,803 static paid Toffolis for the Exp-410 stage plus this tail.
- The script writes the KMB here, and `result.json` records its SHA-256.

The post-Exp-410 signature `added[24:30] == 000000` selects p0 on the checked
corpus. Word bits 47 and 46 temporarily hold a p0 marker and a one-case
selector for the six sparse mappings. The compact case predicates separate
each source and output from the union of all 13 source and target words, so a
completed mapping cannot activate a later case. Both temporary bits are
restored before the dense `(4095, 1, 1, 1)` mapping, which uses stable word bit
3 as its direct branch predicate.

## Reproduce

From the repository root:

```powershell
& '..\..\.venv\Scripts\python.exe' 'experiments\exp-421-p0-selective-decoder-tail\p0_selective_tail.py'
```

The simulator check covers the 768 valid BM states used by Exp-410. It does
not claim correctness on arbitrary 78-bit strings or test coherent
superpositions.
