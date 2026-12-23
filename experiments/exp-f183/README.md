---
id: exp-f183
title: Verify V11 against the R24 inverse
task: invsqrt
status: done
commit: 09f6b94
result: Verified 18 members, local GM 33.82493573.
date: 2026-12-23
---

> **Benchmark only.** [Exp-f193](../../experiments/exp-f193/README.md) found that 14 public chemistry loaders pass sequential verification but disagree with the documented XOR on other target words. Keep these archives out of submission pending correction or clarification.

## Hypothesis

The V11 circuit in the Kozykappa notebook matches the Wellkilo digest and reduces verified inverse cost at fixed width.

## Prediction

Expect Q36, mean 1405–1406 Toffolis, 59180–59185 cost and at least 0.03 GM improvement over R24 at fixed DQI and chemistry.

## Method

Extract the XZ payload without executing notebook code. Require SHA-256 3366a5da95bb4a8001f0c694056252d2ff05eb66c43d5482131431588d046b0a. Run the bundled default verifier with all 200540928 shots and compare to exp-f182. Reuse the same DQI and chemistry only with full receipts.

## Sources and reproduction

[Kozykappa](https://www.kaggle.com/code/kozykappa/vqcc-33-82499-compact-quantum-circuits) embeds the [Wellkilo V11](https://www.kaggle.com/code/wellkilo/lb-33-82498-vqcc-v11-inverse-square-root) circuit. Credit also goes to Syed Asad Ali, Maoxin R24 and Özer J5. Keep compiled files local.

```powershell
$py = ".venv/Scripts/python.exe"
& $py -I experiments/exp-f183/restore.py
& $py -I data/verifiers/invsqrt/verify_submission_invsqrt.py experiments/exp-f183/out/invsqrt.kmb
& $py -m src.tools.assemble_portfolio exp-f183
```

Restore exp-f175 chemistry and exp-f182 M15 first. See the [combined instructions](../../module/public-portfolio.md).

## Results and conclusion

The prediction held. [V11](invsqrt.json) passed 200,540,928 shots at Q36, with 1,405.25013 mean Toffolis and cost 59,181.65. The worst error reached 99.9812% of tolerance at x = 27. Keep this input in regression checks. The maximum Toffoli count rose from 1,564 to 1,744 even as the mean fell.

With M15 and fixed chemistry, [GM](results.json) rises from 33.79156 to 33.82494 (+0.03337). With exp-f171 DQI, the [control](../../evals/2026-12-23-v11-fallback.json) reaches 33.81216. Rebuild the control by adding `--fallback` to the assembly command.

## Status

2026-12-23 complete. ZIP checked locally. No submission.
