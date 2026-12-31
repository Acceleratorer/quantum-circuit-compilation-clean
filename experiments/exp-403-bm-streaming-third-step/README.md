# Exp-403 — S2 update on the old-L=0 branch

This experiment composes Exp-399’s two-symbol stream state with the complete BM update for the old `L=0` branch. It keeps `S3` pending. On this branch, `C1=C2=0` and `last=1`, so the next discrepancy is `S2` and the ratio step needs no field division:

| `S2` discrepancy | Result |
| --- | --- |
| `0` | `C3=0`, `L=0`, shift `4`, last discrepancy `1` |
| nonzero | `C3=S2`, `L=3`, shift `1`, last discrepancy `S2` |

The circuit is identity on old `L=1` and `L=2` states. It measures **Q=78** and **351 static paid Toffolis** including Exp-399’s two-symbol stage. The L=0 branch exhausts all 4,096 `S2` values. Across **28,930 structured cases**, the targeted branch matches `bm_state_model`, other L branches match the scoped identity, `S3` is preserved, `B1` is clean, and phase flips are zero.

The next unimplemented step covers old `L=1` and `L=2`. Their discrepancy is `S2 + C1²·last`; it must be divided by the nonzero last discrepancy, routed to C2 or C1, and used to replace last discrepancy only when nonzero. Those branch-controlled arithmetic and cleanup schedules are not measured here. This is not an all-branch three-symbol map or a full encoder, and no width impossibility is claimed.

## Reproduce

```powershell
.\.venv\Scripts\python.exe experiments\exp-403-bm-streaming-third-step\third_step_l0.py
```

The script writes the ignored KMB circuit and [`result.json`](result.json) beside itself.
