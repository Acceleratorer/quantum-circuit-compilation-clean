---
id: exp-183
title: Verify V11 against the R24 inverse
task: invsqrt
status: running
date: 2026-12-23
---

## Hypothesis

The V11 circuit in the Kozykappa notebook matches the Wellkilo digest and reduces verified inverse cost at fixed width.

## Prediction

Expect Q36, mean 1405–1406 Toffolis, 59180–59185 cost and at least 0.03 GM improvement over R24 at fixed DQI and chemistry.

## Method

Extract the XZ payload without executing notebook code. Require SHA-256 3366a5da95bb4a8001f0c694056252d2ff05eb66c43d5482131431588d046b0a. Run the bundled default verifier with all 200540928 shots and compare to exp-182. Reuse the same DQI and chemistry only with full receipts.

## Sources and reproduction

[Kozykappa](https://www.kaggle.com/code/kozykappa/vqcc-33-82499-compact-quantum-circuits) embeds the [Wellkilo V11](https://www.kaggle.com/code/wellkilo/lb-33-82498-vqcc-v11-inverse-square-root) circuit. Credit also goes to Syed Asad Ali, Maoxin R24 and Özer J5. Keep compiled files local.

```powershell
$py = ".venv/Scripts/python.exe"
& $py -I experiments/exp-183/restore.py
& $py -I data/verifiers/invsqrt/verify_submission_invsqrt.py experiments/exp-183/out/invsqrt.kmb
& $py -m src.tools.assemble_portfolio exp-183
```


## Status

2026-12-23 extracted 284035 bytes matching the expected digest. Default inverse verification started at 00:50 local under PID 33924. Check out/full.json before assembly.
