# Exp-318: Complete the numerical pair-parity screen

This continues [exp-316](../exp-316/README.md) on the same numerical InvSqrt and full-domain HMR0 phase features. Its immutable 156-case prefix (78 pairs) is checked against the archived exp-316 receipt, copied unchanged and skipped during computation. The remaining 153 pairs are targeted without rerunning the original cases. The planned final coverage is 231 pairs, with a control and a targeted rotation-30 deletion for each.

The original experiment's scope still applies: finite-precision generated-constraint LP on fixed phase features and one measurement branch. A favorable model estimate would require independent official verification. Infeasibility is not an exact certificate or a lower bound on other InvSqrt algorithms. No aggregate score follows from this feature screen alone.

The continuation rejects a different source circuit, feature hash, domain, pair seed, baseline margin, case order or an unreviewed emitted candidate in the inherited prefix. Both continuation and pair-phase tests pass before launch. The source report and its published hash remain unchanged. `segment_elapsed_seconds` counts new work and `elapsed_seconds` includes inherited time; the budget applies to the new segment.

```powershell
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-316/test_prefix.py
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-316/test_parity.py
$env:OPENBLAS_NUM_THREADS='2'
.\.venv\Scripts\python.exe -u tmp/github_publish/experiments/exp-316/parity_fit.py --seconds 1200 --continue-from tmp/exp316/summary.json --output tmp/exp318
```

Run from the workspace root with the pinned exp-315 feature archive and source KMX, plus the original exp-316 summary. Use a fresh output directory. Runtime and compact result receipts are stored in the matching evaluation folder; the shared large feature array is not duplicated.

An independent metadata observation at the start returned 86 account submissions, with best returned COMPLETE score 33.88501 and existing team submission 60327337 PENDING. The exact pending reference is monitored without upload retries; those observations are separate from this numerical experiment and do not certify its candidates. Submission descriptions and payloads are not read by that metadata poll.
