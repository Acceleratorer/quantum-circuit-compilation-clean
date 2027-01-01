# Exp-425: Atakan V5 portfolio audit

## Candidate

The pinned candidate is Atakan Aldemir's public V5 archive from
[QCC: Measure Early, Fix the Phase Later](https://www.kaggle.com/code/atakanaldemir/qcc-measure-early-fix-the-phase-later).
The archive is
`tmp/public-refresh-20270101-0336Z/atakan-latest-output/submission.zip`, SHA-256
`522817d4e4c1e0f0c9d32cc050bdbc0e5140f9b7f2911b28cf900f5fdd06af32` (104,599,579
bytes; 18 members; ZIP CRC passes). The member hashes are pinned in
`archive_manifest.json`.

## Evidence

- The archive's InvSqrt circuit passed two public full-domain panels of
  200,540,928 shots each.
- The archive's DQI circuit passed two public panels of 102,400 shots each,
  with zero value or phase errors.
- The public chemistry panels both pass at cost 242,895,129.74086997.
- A fresh local chemistry salt also passes: 78,016 shots, cost
  242,895,129.74086994, and the verifier's submission digest matches both
  public chemistry receipts.
- The separate public targeted readout audit records 12 paired value errors
  over 5,120 targeted shots and names the earlier DQI hash `0ace79af` as its
  comparison baseline. It does not include a per-circuit error breakdown, so
  those errors cannot be assigned entirely to the archived `2ec1a5bb` circuit.
  This targeted audit is distinct from the official panels, which both report
  zero value and phase errors. The raw record is
  [`phase-audit-targeted.json`](reports/phase-audit-targeted.json).
- The fresh local DQI salt is still running. The archive was submitted as
  Kaggle ref `60801528` after the two public official panels and local
  chemistry check passed; its score is pending. The exact upload receipt is
  [`kaggle-submission-60801528.json`](reports/kaggle-submission-60801528.json).

The two public portfolio panels estimate scores of 34.0345253 and 34.0345669,
mean 34.0345461. That is about 0.000816 above our current public best of
34.03373, but it is a reference-cost estimate rather than a Kaggle score.
Atakan's notebook also notes rare DQI replay failures, so the extra local DQI
gate is important.

## Reproduce

From `tmp/github_publish` in PowerShell:

```powershell
& '..\..\.venv\Scripts\python.exe' experiments\exp-425-atakan-v5-dqi-portfolio-audit\audit_candidate.py `
  --extra-chemistry-report experiments\exp-425-atakan-v5-dqi-portfolio-audit\reports\dfthcsos-local-codex-salt.json `
  --targeted-dqi-audit experiments\exp-425-atakan-v5-dqi-portfolio-audit\reports\phase-audit-targeted.json `
  --submission-receipt experiments\exp-425-atakan-v5-dqi-portfolio-audit\reports\kaggle-submission-60801528.json
```

The audit checks archive SHA-256, all member hashes, ZIP CRC, public verifier
receipts, the targeted DQI caveat, the local chemistry report, and the Kaggle
submission receipt. After the local DQI run finishes, pass its JSON with
`--extra-dqi-report` and update the submission receipt from Kaggle CLI output.
`result.json` records the current audit output.

## Limits

This is a public compiled-circuit portfolio, not a source-owned generator.
The projected score is not a leaderboard receipt. No Kaggle submission is
recorded until the fresh DQI run is complete.
