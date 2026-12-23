---
id: exp-f182
title: Hybrid R24 inverse and M15 public benchmark
task: all
status: done
commit: 09f6b94
result: Verified 18 members, local GM 33.79156374.
date: 2026-12-22
---

> **Benchmark only.** [Exp-f193](../../experiments/exp-f193/README.md) found that 14 public chemistry loaders pass sequential verification but disagree with the documented XOR on other target words. Keep these archives out of submission pending correction or clarification.

## Hypothesis

Maoxin123 R24 improves exp-f175 on inverse. The accompanying M15 may improve DQI. Reuse exp-f175 chemistry because its measured cost is lower than the published bundle value.

## Prediction

Expect Q36 and 59,350–59,365 inverse cost, M15 cost below 305 billion, and local GM 33.77–33.81. Reject any component with mismatched digest, failed verification or no improvement.

## Method

Retrieve individual members from maoxin123/vqcc-open-challenge-33794-bundle via the Kaggle CLI. Check the published SHA-256 for the inverse and compressed M15. Decompress locally. Run official verifiers at defaults. Compare component receipts and package only validated improvements. Preserve upstream attribution, keep artifacts local and do not submit.

## Upstream

[Maoxin123 notebook](https://www.kaggle.com/code/maoxin123/qcc-33-795-open-challenge-falsification-ledger) and [Apache-2.0 bundle](https://www.kaggle.com/datasets/maoxin123/vqcc-open-challenge-33794-bundle). See the upstream NOTICE including Syed Asad Ali. These compiled files stay local. No source ownership or prize eligibility is claimed.

## Deviations

The supplementary seed-175 screen used 8,192 inverse inputs at 64 shots per input and 1,024 DQI shots. The latter is statistically insufficient. Even with zero observed errors the upper bound is 1 - 2^(-128/1024) = 0.082996, above 1/16. The first full M15 run was mistakenly cancelled on this basis. The default 102,400-shot run restarted under PID 5472 at 22:34 local time. Only the full reports may be used for assembly.

## Reproduction

Restore the exp-f175 chemistry files with [the public portfolio instructions](../../module/public-portfolio.md). From the repository root run the following with Python 3.12, kickmix 1.0.0 and Kaggle CLI.

```powershell
$py = ".venv/Scripts/python.exe"
& $py -I experiments/exp-f182/restore.py
& $py -I data/verifiers/invsqrt/verify_submission_invsqrt.py tmp/b182/invsqrt/cleanroom_r24_slot1_r23_7_ch0x3cc3_q36.kmb
& $py -I data/verifiers/dqi/verify_submission_dqi.py tmp/b182/dqi/dqi_m15.kmb
& $py -m experiments.exp-f182.assemble
```

Assembly reads the two full verifier JSON files stored in this directory and checks their hashes against the archive. The upstream builder imports modules absent from the bundle, including assemble_r66_e2e and pre_post_14t_r318. Reproduction here uses the pinned binaries.

The second M15 run ended at reboot. The completed run used `.venv/Scripts/python.exe -I src/tools/dqi_checkpoint.py tmp/b182/dqi/dqi_m15.kmb`. Only batch dispatch changed. The wrapper calls the verifier serially and saves each result with its seed tuple. All 400 default batches completed.

## Results and conclusion

The prediction held. [R24](invsqrt.json) passed 200,540,928 shots at Q36 and cost 59,357.17. [M15](dqi.json) passed 102,400 shots at Q900 with zero phase and value errors and cost 304,626,614,249.26. The [portfolio](results.json) gains 0.10677 over exp-f175 and projects to 33.79156. The [control with exp-f171 DQI](../../evals/2026-12-23-r24-fallback.json) projects to 33.77880. Rebuild that control with `.venv/Scripts/python.exe -m src.tools.assemble_portfolio exp-f182 --fallback`.

## Status

2026-12-23 complete. ZIP checked locally. No submission.
