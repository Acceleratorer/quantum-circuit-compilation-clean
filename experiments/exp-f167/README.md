---
id: exp-f167
title: Verify public 63-qubit circuit dataset lead
task: portfolio
status: done
date: 2026-12-22
result: Public 63-qubit invsqrt circuit passes 1.28M-shot verifier but is a known borrowed baseline and does not improve the retained 36-qubit route.
---

# exp-f167 - Verify public 63-qubit circuit dataset lead

## Hypothesis

The public `heliosli/qcc-verified-circuits` dataset may contain a verifier-passing inverse circuit that can be used as a stronger source-owned component.

## Method

Downloaded the dataset with Kaggle CLI and ran the repository's official inverse-square-root verifier on `invsqrt.kmb` using `--max-x 20000`.

## Results

The circuit passed 1,280,000 shots with Q=63, 1,404.09 mean Toffoli count, 1,723.18 Toffoli-equivalent score, and SHA-256 `9ac50386192a544f353ab0f46604e5e072981b8bfc8521e8551c689a9445e3b9`.

The dataset credits this circuit as an unchanged `mrmeows/qcc-1375-open-circuits` structural build. It is therefore a public borrowed baseline, not a new source-owned construction. Its width and cost are worse than the retained 36-qubit inverse route used by the repository's best archive.

## Conclusion

The verifier gate held, but the portfolio hypothesis failed. This dataset is useful as a reproducible baseline and attribution reference. It is not a candidate for submission.

## Status

2026-12-22: Kaggle dataset downloaded and verifier PASS recorded. No submission made.
