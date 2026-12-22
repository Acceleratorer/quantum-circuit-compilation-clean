# Exp-287 — Public InvSqrt 5091 integration

Candidate from Atakan Aldemir's [One Borrowed Qubit, 17 Adders](https://www.kaggle.com/code/atakanaldemir/qcc-one-borrowed-qubit-17-adders), last run 2026-12-21T23:45:52.123000 UTC; notebook version unknown. Apache-2.0 license is retained in [UPSTREAM_LICENSE.txt](UPSTREAM_LICENSE.txt). This integrates public work; it does not claim circuit authorship. Notebook code and downloaded log were neither inspected nor executed.

Candidate SHA-256: `5091a7c4db40bbcc553773503e8f5bab0498a99d95124fd73b14287022051883`. Source archive SHA-256: `2a2738cc683f411994f4073b23e5a4eacf4a24fd2235626af06034fc9a821377`. Exact receipt and license byte hashes are pinned in the builder and local `tmp/exp287/source.json`.

Two upstream full receipts each PASS 200,540,928 shots, with costs 59855.503683208815 and 59855.50155685982. They report 36 qubits, maximum 1,627 Toffolis and 33 rotations. These are upstream observations; independent local checks are tracked separately below.

The builder retains exp279's 18-member archive, pinned SHA-256 `0bdc8e2e1eb3b9eeb2925c90d6ba7bbe0e656fcc967c1f70b1ec02b2eabe0c7e`, replaces only `invsqrt.kmb`, and uses the exp249 streaming builder to verify all 17 remaining member hashes unchanged. It gates on exact source/receipt/license bytes, three independent local PASS receipts, and full metrics equality for sequential versus two-worker limited-domain verification under both salts. The incumbent InvSqrt cost is 59875.75300325285 and displayed score 33.68119. Predictions from those inputs are estimates; Kaggle results are authoritative.

Independent local checks completed PASS with the exact candidate hash and empty stderr logs:

| Check | Shots | Cost |
| --- | ---: | ---: |
| All x=1..3,133,452, one shot per x | 3,133,452 | 59855.477500663175 |
| x=1..19,600, 64 shots/x, default | 1,254,400 | 59855.19325312326 |
| x=1..19,600, 64 shots/x, exp287-independent | 1,254,400 | 59855.57725264495 |

The entire official metrics dictionary matched exactly between sequential and two-worker scheduling for both salts at x=1..19,600 and 64 shots/x. Both task manifests completed with full task coverage. All strict pre-build gates PASS. Local receipts are archived in [evals](../../evals/2026-12-22-exp287/). Limited-domain checks and all-x one-shot checks remain separate from standard full 64-shot validation.

Archive SHA-256: `198d2fa4cd96fed6bd827b405b25834bb176243086570a158875b8a886528639`. All 18 members pass streamed CRC checks, and all 17 other member hashes are unchanged. It was submitted once as **60252445** at 2026-12-22 03:20:09.877 UTC. The **03:52:49 UTC server observation confirms COMPLETE at 33.68499**, up 0.00380 from 33.68119. This actual score takes precedence over the earlier 33.6849877254 projection. The [post-completion leaderboard snapshot](../../evals/2026-12-22-exp287/leaderboard-after-completion.json) places Accelra **378/5,384**, leader 36.97325. See [server status](../../evals/2026-12-22-exp287/submissions.json) and [archive audit](../../evals/2026-12-22-exp287/archive_audit.json). Do not resubmit the same archive.

Both independent standard full local jobs **completed PASS**, observed at 03:35:24 UTC. Each verifies **200,540,928 shots** and all **12,241 original tasks** exactly once; launcher and shard logs are empty. Costs are **59855.503683208815 default** and **59855.445379284945 independent salt**. Every official default metric exactly matches the upstream default receipt; only its additional `hosted_runtime_seconds` metadata is excluded from comparison. Candidate, runner and official verifier hashes match the recorded settings. [Full audit](../../evals/2026-12-22-exp287/full_validation_audit.json), receipts and task manifests are archived separately from upstream evidence. Earlier pending observations and one transient SSL error are superseded by the successful COMPLETE observation.

```powershell

.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-280/test_windows_runner.py

.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-287/test_build.py

& tmp/github_publish/experiments/exp-279/launch_checks.ps1 -Experiment exp287 -CandidateHash 5091a7c4db40bbcc553773503e8f5bab0498a99d95124fd73b14287022051883

.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-280/windows_runner.py bounded-test --circuit tmp/exp287/inputs/invsqrt.kmb --verifier tmp/competition_data_refresh/verifiers/invsqrt/verify_submission_invsqrt.py --output tmp/exp287/scheduler_comparison --max-x 19600 --workers 2 --expected-circuit-sha 5091a7c4db40bbcc553773503e8f5bab0498a99d95124fd73b14287022051883 --alternate-salt exp287-independent

```

The launchers preserve historical exp279 defaults. Exp287 checks use only exp287 paths and independent salt; its optional full jobs use `tmp/exp287/full_jobs/full_default` and `full_alternate`. They preserve nonempty receipts/logs and existing shard directories, reject duplicate live jobs, and record PID/start-time manifests. The scheduler's simulation, tolerances, chunk partition and aggregation remain unchanged.

Unit checks PASS: 11 malformed shard cases, three malformed expected hash cases, preserved historical default, five invalid receipt cases, the existing synthetic 18-member archive replacement, and PowerShell parsing of both launchers. These unit fixtures are not verifier evidence. Binaries and runtime outputs remain outside Git.
