# Exp-405 — S2 BM updates for old L=1 and L=2

Exp-405 composes the Exp-399 two-symbol stream with separate S2 update
circuits for the reachable old-L=1 and old-L=2 subspaces. Each branch is
checked against `experiments/exp-045/bm_state_model.py`.

## Branch maps

For old L=1, the input has `C2=0`, nonzero last discrepancy `ell`, and
`shift=2`. The circuit computes

`d2 = S2 + C1^2 * ell`, `r = d2 / ell`.

- If `r=0`, it leaves `C2=0`, `B1=0`, and `last=ell`; L stays 1 and shift
  advances to 3.
- If `r!=0`, it writes `C2=r`, copies the old C1 into B1, and updates
  `last=d2`; L becomes 2 and shift becomes 1.

For old L=2, the input has `C1=0`, `C2=ell!=0`, and `shift=1`. The circuit
computes `r=S2/ell`, writes `C1=r`, preserves `C2=ell`, B1, and last, keeps
L=2, and advances shift to 2. This covers both zero and nonzero S2 ratios.

Both circuits preserve the pending S3 word. Their temporary division and
multiply work borrows existing clean wires and returns them before exit.

## Results

| Branch | Structured cases | Q | Peak borrowed wires | Static paid Toffolis |
| --- | ---: | ---: | ---: | ---: |
| Old L=1 | 28,668 | 78 | 25 | 790 |
| Old L=2 | 12,286 | 77 | 22 | 472 |

Every simulated prefix enters the requested old-L subspace. Both outputs
match the BM state model, preserve S3, match B1, and have zero phase flips.
The coverage is deterministic and structured, not an exhaustive sweep of all
four-symbol prefixes.

These are two standalone subspace circuits. They do not form one
selector-controlled S2 update, and S3 is still pending. No universal
L=0/1/2 S2 map or complete four-symbol BM encoder is claimed.

## Reproduce

From the repository root:

```powershell
& .\.venv\Scripts\python.exe experiments\exp-405-bm-streaming-third-branches\third_step_subspaces.py
```

The script writes `result.json` and the ignored `l1_subspace.kmb` and
`l2_subspace.kmb` circuits in this directory.
