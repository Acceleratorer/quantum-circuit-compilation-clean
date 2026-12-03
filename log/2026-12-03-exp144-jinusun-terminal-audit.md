# 2026-12-03 — exp-144 JinuSun terminal audit

Command sequence:

```powershell
kaggle kernels status jinusun/vqcc-lb-33-62317-slack-tightened-chem-audit
kaggle kernels output jinusun/vqcc-lb-33-62317-slack-tightened-chem-audit -p kaggle/staging/jinusun-3317-final
```

The kernel reached `COMPLETE`. Its receipt passed all archive-member hash checks and the official invsqrt, DQI, and chemistry verifiers. DQI remained `306,423,123,329.58777` with one value error; the chemistry refit passed but reduced cost only by about `7,059.48` units. The local GM was `33.57154766126134`. The derived source-owned DQI tie gate is `255,525,221,514.835`, so the candidate was not submitted.

Evidence is in `evals/2026-12-03-exp144-jinusun-terminal-audit.json`; the raw output stays in ignored local staging.
