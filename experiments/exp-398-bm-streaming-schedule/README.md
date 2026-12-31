# Exp-398 — streaming BM state and next ratio

This is an independent streaming route from Exp-393’s pivot-ratio rewrite. It implements the exact BM state through `S0`, then computes the normalized discrepancy ratio needed for the next round. `S0` already equals the first stored coefficient `C1`, so it stays in place. The pending `S1` is replaced by `(S1 + S0²) / last`, while `S2:S3` stay untouched.

For `S0=0`, the prior last discrepancy is 1; otherwise it is `S0`. The circuit records that nonzero denominator, uses it to divide, and restores `S0`. It borrows 22 wires from the `B1` and last-discrepancy output areas for the streamed inverse and multiply. It peaks at **Q=77** (within the 78-wire budget) and costs **201 static paid Toffolis**; the highest shift bit stays zero and is not referenced in the emitted KMB. `B1` is clean at exit and the borrowed workspace has been reused for the expected last-discrepancy output.

The check compares the ratio with the BM model for all 4,096 values of `S0` using a deterministic pending suffix, plus forced all-zero, zero-discrepancy, and edge cases. The zero discrepancy with a nonzero pending suffix is covered. Output state, clean `B1`, and zero phase flips pass.

The next obstruction is the second-round state update. A zero next discrepancy changes the scalar state differently from a nonzero one, and for `S0=0` the nonzero branch replaces `L`, shift, last discrepancy, and `B`; for `S0≠0` it updates `C1` while keeping `L` and last discrepancy. Those controlled updates are not measured here, so this remains a stage rather than the complete four-symbol map or a candidate submission.

## Reproduce

```powershell
..\..\.venv\Scripts\python.exe experiments\exp-398-bm-streaming-schedule\streaming_ratio.py
```

The script writes the ignored KMB circuit and [`result.json`](result.json) beside itself.
