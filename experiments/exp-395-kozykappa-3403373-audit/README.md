# Exp-395 — audit Kozykappa's 34.03373 portfolio output

## Result

Kozykappa's [Reducing Chemistry Instructions](https://www.kaggle.com/code/kozykappa/34-03373-reducing-chemistry-instructions) output is an 18-member archive with SHA-256 `cc34fff42da2d3b5b55734141f3872f676cb24529815a247a138c27673b5a354`. It has the same member names as the current-best archive (`60773620`, SHA-256 `d3e4d4cf749f30a4073b5940f928081d10466010dcaeace1731f0dc13e4cfd38`); 17 members differ and DQI is byte-identical.

The official local DFTHCSOS verifier passed the candidate at all 78,016 shots, with chemistry score `242895129.50532824` and canonical digest `c79804bc6fdda3a63bf3ff33b46ede5ac6141a77d19b8e0d6d2f9034c825c75e`. The NPZ's raw byte hash is `5a0f9d21f3820aed8e7702e4fe5db254dfc648da1809e1f6346ec19e4a31f929`; the verifier digest is a different, canonical hash over parsed circuit and factorization data.

The archive's carried receipts report PASS twice for InvSqrt (200,540,928 shots each) and DQI (102,400 shots each). These two components were not re-run locally: the official verifier only parallelizes with `fork`, which is unavailable in the local Windows runtime, so a local full run would be serial. The candidate archive's carried receipts are preserved in `logs/carry_audit.json` and are tied to the candidate circuit hashes.

The public kernel log reports local panel estimates `34.033645796` and `34.033612315`. There is no Kaggle score for this candidate, and the estimates do not establish an improvement over the current `34.03365`. The notebook output was not submitted.

## Evidence

- `audit_output.py` checks both archive hashes, ZIP CRCs, the member manifest, receipt-to-circuit hashes, and local score estimates. It writes `evals/2026-12-31-exp395-kozykappa-3403373-audit.json`.
- `logs/local_dfthcsos_candidate.json` contains stdout from the local official DFTHCSOS verifier.
- `logs/carry_audit.json` contains the public kernel's carried InvSqrt, DQI, and DFTHCSOS receipts.
- `logs/public_kernel.log` contains the public kernel log, including the two local panel estimates.

## Reproduce

Run the audit script with the candidate output directory and exact baseline archive:

```powershell
python experiments/exp-395-kozykappa-3403373-audit/audit_output.py `
  --candidate-dir <downloaded-kernel-output-folder> `
  --baseline-zip <current-best-submission.zip>
```

To reproduce the local DFTHCSOS verification, extract `submission.zip` to a temporary folder and run from `tmp/competition_data_refresh/verifiers`:

```powershell
..\..\..\.venv\Scripts\python.exe dfthcsos\verify.py <extracted-folder>\dfthcsos
```

## Boundary

This is a provenance and local-score audit of a public compiled archive. It does not claim a new Kaggle score or a source-owned improvement.
