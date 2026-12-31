# Exp-399 — controlled second streaming BM update

Exp-399 composes Exp-398’s state and normalized discrepancy ratio with the full BM update for `S1`. It keeps `S2:S3` pending in the remaining two prefix words. The three resulting cases are:

| First symbol / ratio | Coefficients after `S1` | `L`, shift, last |
| --- | --- | --- |
| `S0=0`, ratio `0` | `C1=C2=0`, `B1=0` | `L=0`, shift `3`, last `1` |
| `S0=0`, ratio nonzero | `C2=ratio`, `B1=0` | `L=2`, shift `1`, last `ratio` |
| `S0!=0`, any ratio | `C1=S0+ratio`, `C2=B1=0` | `L=1`, shift `2`, last `S0` |

The measured circuit uses **Q=77**, borrows **22** wires for streamed division, and costs **292 static paid Toffolis**. The checked branches include zero ratio with both zero and nonzero `S0`, and nonzero ratio with zero `S0`. All 24,834 cases match the repository BM model; the pending suffix is preserved, `B1` is clean, and phase flips are zero.

This is the two-symbol streaming state, with pending `S2:S3` held in the `C3:C4` register slots. The complete four-symbol BM state and final input cleanup are not implemented.

## Reproduce

```powershell
..\..\.venv\Scripts\python.exe experiments\exp-399-bm-streaming-second-step\second_step.py
```

The script writes the ignored KMB circuit and [`result.json`](result.json) beside itself.
