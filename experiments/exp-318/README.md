# Exp-318: Complete the numerical pair-parity screen

This completes [exp-316](../exp-316/README.md) on the same numerical InvSqrt and full-domain HMR0 phase features: **231 pairs, 462 cases**. All 231 controls have negative estimated cost savings; all 231 targeted rotation-30 deletions are reported infeasible by HiGHS on generated constraint subsets. No parity candidate is emitted. The best control, bits 19 and 20, still costs an estimated **23.5938381184 T** more.

The immutable original 156-case prefix (78 pairs) is checked against the archived exp-316 receipt, copied unchanged and skipped. The first continuation reaches 403 cases at its time budget; a second continuation copies that exact prefix and completes the last 59 cases. Total recorded time across the original and both continuation segments is 1,943.702 seconds. Neither old case set is recomputed.

The original experiment's scope still applies: finite-precision generated-constraint LP on fixed phase features and one measurement branch. A favorable model estimate would require independent official verification. Infeasibility is not an exact certificate or a lower bound on other InvSqrt algorithms. No aggregate score follows from this feature screen alone.

The continuation rejects a different source circuit, feature hash, domain, pair seed, baseline margin, case order or an unreviewed emitted candidate in the inherited prefix. Both continuation and pair-phase tests pass before launch. The source report and its published hash remain unchanged. `segment_elapsed_seconds` counts new work and `elapsed_seconds` includes inherited time; the budget applies to the new segment.

```powershell
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-316/test_prefix.py
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-316/test_parity.py
$env:OPENBLAS_NUM_THREADS='2'
.\.venv\Scripts\python.exe -u tmp/github_publish/experiments/exp-316/parity_fit.py --seconds 1200 --continue-from tmp/exp316/summary.json --output tmp/exp318
.\.venv\Scripts\python.exe -u tmp/github_publish/experiments/exp-316/parity_fit.py --seconds 900 --continue-from tmp/exp318/summary.json --output tmp/exp318_tail
```

Run from the workspace root with the pinned exp-315 feature archive and source KMX, plus the original exp-316 summary. Use fresh output directories. Checkpoints now use atomic file replacement. Runtime and complete compact result receipts are stored in [the evaluation folder](../../evals/2026-12-23-exp318/); the shared large feature array is not duplicated.

An independent metadata observation at the start returned 86 account submissions, with best returned COMPLETE score 33.88501 and existing team submission 60327337 PENDING. The exact pending reference is monitored without upload retries; those observations are separate from this numerical experiment and do not certify its candidates. Submission descriptions and payloads are not read by that metadata poll.

That existing team submission subsequently completes at **33.54929**; best returned COMPLETE remains **33.88501**. A separate, explicit numerical-only download finds changed InvSqrt hash `62082632...`, still 36 qubits, 1,559 static Toffoli-like gates and 33 rotations. Its limited official check passes 1,254,400 shots at cost 58,454.54099084994, apparently below current 58,867.29060296836. Whole-input checking in [exp-319](../exp-319/README.md) removes that apparent gain. Other members of the team archive are not opened, and no reason for its aggregate score is inferred. `inspect_team_submission.py` and `screen_team.py` reproduce only this numerical inspection and limited screen.

A supplemental existing transported-AND structural scanner, window 500 and scratch targets q22+, finds zero candidates on the original `469dd662...` numerical circuit. This only excludes its specific prefilter template; no general width/scheduling bound or phase-correction rewrite is claimed.
