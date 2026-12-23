# Exp-249 — Public Atakan v29 InvSqrt integration

Candidate SHA-256 `56938053beb580577bfbd63c43619f4cb80f5b9ed845e6838626166d17e809e5` is integrated byte-for-byte from the public [cost surface and phase checks notebook](https://www.kaggle.com/code/atakanaldemir/qcc-cost-surface-and-phase-checks). Its catalog identity attributes it to Atakan Aldemir, version 29, release 2026-12-20 22:35, Apache-2.0. This is source attribution from the catalog, not a claim that this experiment created the circuit.

The [upstream default receipt](../../evals/2026-12-21-exp249/upstream_default.json) and [upstream alternate receipt](../../evals/2026-12-21-exp249/upstream_alternate.json) both report PASS on 200,540,928 shots at costs 60004.05626249892 and 60004.04555944184. Retained InvSqrt SHA `25090d7b9d851fea509636d12b3aa514a6856923ec01f1d42b2f7fe68f9376d2` has recorded cost 60049.04091136321. Both use 36 qubits; the candidate's static maximum Toffoli count is 1,780 instead of 1,781. Other recent public InvSqrt candidates inspected had weaker evidence or higher claimed costs.

Independent local full verification uses the unmodified official script, all default problem parameters and shots, four requested workers per run, default salt and `exp249-independent` salt. Both runs have now completed **PASS at 200,540,928 shots each**, matching the exact staged candidate hash: [local default receipt](../../evals/2026-12-21-exp249/local_full_default.json) and [local independent-salt receipt](../../evals/2026-12-21-exp249/local_full_alternate.json). Costs are 60004.05626249892 and 60004.033709556505. These completed after submission; they are separate from the upstream receipts used at submission time. The alternate salt is local validation, not a claim about Kaggle's private salt.

From the task workspace containing `.venv`, `tmp/competition_data_refresh` and the staged candidate:

```powershell
& tmp/github_publish/experiments/exp-249/launch.ps1 -Workspace (Get-Location).Path
```

The first execution sessions disappeared without receipts and OS inspection confirmed no surviving corresponding verifier main processes. The launcher starts bounded hidden processes and saves their PIDs/start times in ignored `tmp/exp249/jobs.json`. Monitor the actual process and matching start time; the state file alone does not prove liveness. Existing candidate verifier processes prevent a duplicate launch, and matching complete PASS receipts are reused. A delayed-output probe confirmed stdout redirection survives the launching shell's exit. PowerShell may parse ISO timestamps as DateTime; compare UTC ticks, not a formatted string to the deserialized object.

The official `_run_parallel` falls back to a sequential loop when `fork` is unavailable, including this Windows host. Increasing batch size was separately benchmarked on a deliberately limited domain of x=1..19,600 with 64 shots each. Both batch sizes 256 and 12,544 pass **1,254,400 shots**. Timings 40.27 and 39.40 seconds show only 1.022× improvement; these are throughput probes, not full-competition validation. The [local functional receipt](../../evals/2026-12-21-exp249/local_smoke_receipt.json) is from that limited domain, and its score is not used as a full benchmark cost.

At submission time the archive used explicit upstream-receipt mode: two upstream complete PASS receipts matching the exact candidate hash plus the independent local functional check. The local full runs had not completed then. Kaggle's grader supplied the authoritative competition result; both independent local runs subsequently completed PASS.

```text
python build.py tmp/exp240_alex/submission.zip tmp/exp249/invsqrt.kmb tmp/exp249/upstream_receipts tmp/exp249/submission.zip upstream tmp/exp249/batch_probe/batch_256.json
```

`build.py` checks the retained archive hash and both full receipts, streams every archive member through CRC validation and hashing, replaces exactly `invsqrt.kmb`, then independently reopens and hashes the resulting 18 members. All other 17 member hashes must match. The [archive audit](../../evals/2026-12-21-exp249/archive_audit.json) records upstream provenance explicitly. Its projection **33.657166651** uses the worse upstream cost, not a local full result or Kaggle score. Binaries and local process metadata remain outside Git.

Kaggle accepted submission **60210108** on 2026-12-21T08:54:03 UTC, leaving four daily submissions at upload time. The refreshed [submission snapshot](../../evals/2026-12-21-exp249/submission.json) is **COMPLETE at 33.65717**, up from 33.64876 and matching the projected displayed score. The [leaderboard download](../../evals/2026-12-21-exp249/leaderboard.json), timestamped 2026-12-21T09:33:39 UTC, places team Accelra at **508 of 5,346**; the leader remains 36.97325. Both independent local full checks subsequently completed as documented above. The Top 1 objective remains unmet.
