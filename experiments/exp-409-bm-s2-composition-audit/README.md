# Exp-409 — S2 composition audit

## Result

The old-L=0 suffix from Exp-403 and old-L=1/L=2 suffixes from Exp-405 were
tested against one shared Exp-399 base. The suffixes were also appended
unconditionally in L0, L1, L2 order as a composition probe. That circuit is
Q78/T1029, but it is not a valid all-branch S2 update: it mismatches the BM
model on all 768 probes and records 240 phase flips. S3 remains unchanged in
those probes.

The deterministic input set contains 256 old-L=0, 256 old-L=1, and 256
old-L=2 prefixes. Each suffix was run separately across all 768 inputs to
measure its selected branch and off-branch behavior:

| Exp-399 base + suffix | Target map | Off-branch identity | Off-branch phase flips | Q | Static paid Toffolis |
| --- | --- | --- | ---: | ---: | ---: |
| Exp-403 L0 | Pass, 256/256 | Pass, 512/512 | 0 | 78 | 351 |
| Exp-405 L1 | Pass, 256/256 | Fail, 512/512 | 122 | 78 | 790 |
| Exp-405 L2 | Pass, 256/256 | Fail, 511/512 | 133 | 77 | 472 |

All three suffixes preserve S3 on this set. The L1/L2 branches pass on their
own subspaces; their off-branch phase results show why they cannot be
appended as-is.

## Selector and cleanup blocker

The Exp-405 L1 safe multiply needs 25 borrowed clean wires. A build with 24
fails at the inverse stream with `need 1 clean wires; only 0 remain`; 25
builds at Q78. Adding a separate persistent selector outside that pool gives
Q79 in the measured layout. This is not a lower bound: an existing flag bit
could hold the selector if the temporary flags and cleanup schedule were
redesigned.

The current L1/L2 divide calls `inverse_stream_forward` on `last`. That helper
uses HMR on its input register. A generic gate-controlled wrapper cannot
leave HMR unconditional when a branch selector is false, because `last` then
holds data that must remain untouched. Kickmix exposes no direct
`controlled_hmr` builder method. A selector-controlled suffix therefore needs
a coherent conditional cleanup implementation or a different shared divider.
Exp-409 does not claim this obstruction proves no Q78 solution exists.

## Reproduce

From the `tmp/github_publish` repository worktree:

```powershell
& ..\..\.venv\Scripts\python.exe experiments\exp-409-bm-s2-composition-audit\compose_audit.py
```

The script writes `result.json` and the ignored
`naive_unconditional_composition.kmb` probe in this directory.
