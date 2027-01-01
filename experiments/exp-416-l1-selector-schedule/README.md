# Exp-416: reversible L1 selector schedule

This experiment applies Exp-405's L1 S2 update after the shared Exp-399 base
and Exp-403 L0 map. It keeps the old-L1 selector intact during controlled
HMR/transcript work, then copies it into a clean linear wire for the output
state update and clears that copy from the final prefix signature.

## Reproduce

From the `tmp/github_publish` worktree:

```powershell
& 'D:\Code\Kaggle\competitions\Google Quantum AI\.venv\Scripts\python.exe' experiments\exp-416-l1-selector-schedule\l1_selector_probe.py
```

The probe writes the measured outcome to `result.json`.

## Result

The probe matches the target model on all 768 checked prefixes: 256 each for
old L0, L1, and L2. The L1 update matches all target states, while the L0 and
L2 off-branches remain unchanged. It preserves S3, leaves borrowed scratch
released, and has no phase flips.

| Peak Q | Static paid Toffolis | Peak borrowed wires | Peak HMR scratch | State mismatches | Phase flips |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 78 | 13,375 | 31 | 12 | 0 | 0 |

## Limits

Verification covers the repository's 768-prefix basis corpus only. It does
not test arbitrary 78-bit inputs or selector superpositions, and it does not
complete the L2 S2 update.
