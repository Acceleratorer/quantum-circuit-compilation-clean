# 2026-12-03 — exp-146 dead-Toffoli audit

```powershell
kaggle kernels pull kozykappa/vqcc-33-6234-frontier-48-dead-toffolis-audit -p kaggle/staging/kozy-6234 -m
kaggle kernels output kozykappa/vqcc-33-6234-frontier-48-dead-toffolis-audit -p kaggle/staging/kozy-6234
```

The public invsqrt audit found 48 never-run Toffoli-like operations but zero safe deletions. The redraw passed the official verifier at `60127.7627607106`; the measured rotation saving is `3.85e-06` Toffoli-equivalent per shot. DQI was unchanged. No submission was made.
