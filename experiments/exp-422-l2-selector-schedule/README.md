# Exp-422: L2 selector schedule

This probe appends the old-L2 S2 update to the shared Exp-399 base, Exp-403 L0
map, and Exp-416 L1 update. It verifies the combined circuit against the BM
state model over the repository's 768-prefix corpus.

## Reproduce

From `tmp/github_publish` in PowerShell:

```powershell
& '..\..\.venv\Scripts\python.exe' experiments\exp-422-l2-selector-schedule\l2_selector_probe.py
```

The command writes the measured receipt to `result.json`.

## Schedule

- Temporarily clear B1 with the existing `linear[1]` and C1 relation, then use
  B1 as clean ladder scratch to compute the exact `C1 == 0, L == 2, shift == 1`
  selector into `linear[2]`.
- Keep B1 as the clean HMR pool during the controlled divide. The branch-local
  work pool uses wires that are zero on the selected old-L2 subspace. B1's
  high bits are last-resort work candidates; the pool excludes any borrowed
  wire when allocating HMR scratch.
- Restore B1 before changing C1. Transfer the ratio from S2 into C1, clear S2,
  advance shift from 1 to 2, and uncompute the selector from the output
  signature `L == 2, shift == 2`.

Controlled CCX and CCZ operations use a dirty borrowed wire with a reversible
compute/use/uncompute sequence, so they do not require an additional allocated
qubit.

## Measured result

| Peak Q | Static paid Toffolis | Peak borrowed wires | Peak HMR scratch | State mismatches | Phase flips |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 78 | 18,838 | 28 | 12 | 0 | 0 |

All 768 rows match the BM target model: 256 each for old L0, L1, and L2. The
old-L2 cases match the update, all L0/L1 off-branch rows remain unchanged, S3
is preserved, borrowed scratch is released, and the temporary high-L bit is
clean at output.

## Limits

Verification covers the 768 corpus basis states. It does not establish the
mapping for arbitrary 78-qubit inputs or a leaderboard score. No Kaggle
submission or Git operation is part of this experiment.
