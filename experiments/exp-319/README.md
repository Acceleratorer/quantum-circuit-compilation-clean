# Exp-319: Whole-domain check of the team's changed numerical circuit

The candidate is the exact InvSqrt member of existing team submission **60327337**, SHA-256 `620826329e008b34f7575aba8609e3729c090c55c1bcde369a64f92026bf0d7b`. It is a teammate artifact, not a circuit synthesized by the parity search. Only this numerical member is inspected. The unchanged official verifier and existing exp-307 checkpoint runner are both SHA-pinned; the wrapper's source hash is included in settings.

The numerical circuit passes its limited check at cost **58,454.54099084994**, versus incumbent **58,867.29060296836** at the same limited scope. However, checking all **3,133,452 legal x at one shot each** passes at **58,867.95470317821**, versus incumbent **58,867.64184247379** at that same whole-input scope. Both whole-input receipts have the same rotation-synthesis epsilon. The limited-domain apparent gain therefore does not persist across the input domain. The small remaining cost difference does not demonstrate an expected resource saving.

Before the whole-input run, a smoke check compares direct native execution with the sharded scheduler on all 130,816 requested shots. Their entire metric dictionaries match exactly. The whole-input one-shot job then completes all 24 unique native tasks, with empty worker logs. This is not a full-domain 64-shot proof or a proof over all measurement histories.

A separate full64 job is started with four workers and 1,533 native tasks for 200,540,928 shots. It is deliberately stopped after the whole-input result removes the expected benefit. Only its verified coordinator/worker process tree is terminated; later CIM checks confirm the known processes and matching workers are absent. The initial immediate absence check still reports remaining PIDs and throws; a separate follow-up confirms termination before the cancellation receipt is written. Incomplete checkpoints remain preserved. The original manifest's last state is `running` because of the controlled stop; `cancellation.json` records the terminal disposition. There is no complete full64 metrics file and no full64 PASS claim.

No replacement portfolio is built or uploaded. No other-family artifact is parsed or optimized. Full receipts, partial checkpoint identities and the cancellation record are in [the evaluation folder](../../evals/2026-12-23-exp319/).

`audit_results.py` regenerates the official one-shot task identities, checks exact unique coverage, reaggregates the saved native rows through the original verifier and requires the entire metric dictionary to match. It also checks the cancellation disposition and same-scope incumbent comparison.

```powershell
.\.venv\Scripts\python.exe -u tmp/github_publish/experiments/exp-319/verify_candidate.py smoke --output tmp/exp319/smoke
.\.venv\Scripts\python.exe -u tmp/github_publish/experiments/exp-319/verify_candidate.py one-shot --output tmp/exp319/one_shot
.\.venv\Scripts\python.exe -u tmp/github_publish/experiments/exp-319/verify_candidate.py full64 --workers 4 --output tmp/exp319/full64
```

These commands require fresh directories and the pinned numerical source/verifier/runner. Batching uses the verifier's documented flag (2,044, which divides both full-domain shot totals); official verification code is unchanged. The last command is recorded for reproducibility, not an automatic restart recommendation for the rejected candidate. `--resume-from` can read matching immutable prefix checkpoints into a fresh output directory; settings and task identities must match.
