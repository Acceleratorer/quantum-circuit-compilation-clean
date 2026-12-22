# Exp-302: Independently full-verified InvSqrt fallback

Both resumed full runs now PASS **200,540,928 shots and all 12,241 unique tasks each**, at costs **59357.167781720535** and **59357.12981763971**. The strict validator checks all shard index sequences, settings fingerprints, pinned verifier/runner and empty logs. [Completion evidence](../../evals/2026-12-22-exp302/completed_validation.json) supersedes the historical running observations below. The jobs finished normally before a supersession cancellation was attempted; the cancellation guard saw final receipts and stopped without killing a process.

No exp-302 archive is built or submitted. The lower-cost V11 successor in exp-308 has already completed Kaggle scoring at **33.81236**. Preserve these full receipts as a verified fallback; do not submit the older component merely because its local runs have finished.

Only the benign fixed-point InvSqrt component is a candidate replacement. The source is [Maoxin's public notebook](https://www.kaggle.com/code/maoxin123/qcc-33-795-open-challenge-falsification-ledger), last-run metadata 2026-12-22 04:54:25.397 UTC. Its previously running worker completed and its new output became available after exp-301. The notebook title's 33.795 is the author's claim, not our measured result. Notebook algorithm cells were neither inspected nor executed.

The downloaded archive SHA256 is `2a5e4840c1cfe0edb45e65e5e938ab0ab3fbed492c784226abcd06fba29a747e`; candidate InvSqrt SHA256 is `bb1ada0be6aba3b8a9d0e46f0378a7fd3b7a08632ccd810533e140f3e5f9f61c`. The Apache-2.0 license and relevant attribution are preserved alongside this file. Source NOTICE credits Syed Asad Ali and the earlier contributors identified in the excerpt. Binaries remain outside Git.

Independent completed checks all PASS:

| Scope | Shots | Cost |
|---|---:|---:|
| Every legal x, one shot each | 3,133,452 | 59356.988676894616 |
| x=1..19,600, default salt, 64 shots/x | 1,254,400 | 59357.41972278307 |
| Same limited domain, independent salt | 1,254,400 | 59357.02491092082 |

Worst observed error/tolerance is 0.9998116893350331 at x=27. Sequential and two-worker execution give exactly equal entire metric dictionaries for both limited-domain salts, with all 77 tasks validated. These checks do not substitute for full-domain 64-shot verification.

Two full-domain runs started at 05:33:21 UTC on 2026-12-22, four shards per salt. At the 05:57 UTC observation both launchers match their original PID/start time, both manifests remain running, and all stderr logs are empty. Each must independently PASS 200,540,928 shots and exactly 12,241 unique tasks before the builder can emit an archive. The runner is pinned and remains unchanged while running.

Recovery: by 06:31 UTC the original launchers and all verification children were absent, with no final receipts or shard results. Those incomplete files are preserved under `tmp/exp302/interrupted_20261222T0631`; stale RUNNING manifests are not evidence of a live job or a PASS. The narrowly scoped `restart_full.ps1` checks OS process absence and preserves old files before relaunching only the two full checks. The new launchers started at 15:25:32 UTC. Completed limited and all-x receipts were retained unchanged.

The source Chemistry receipt is worse than the retained verified Chemistry cost (244111998.1215994 versus 244109870.41215408), so it is rejected. The prospective archive preserves the other 17 incumbent members unchanged. No archive has yet been built or submitted for exp-302. The latest confirmed Kaggle result remains exp-287 at 33.68499; Top 1 remains unachieved.

Run from the workspace root after both full jobs complete:

```powershell
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-302/test_build.py
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-302/build_current.py
```

The builder rejects incomplete runs, mismatched inputs/settings/verifier/runner, nonfinite costs, nonempty logs and incomplete or duplicated shard coverage. It also requires the exact two-salt scheduler comparison. Inspect the resulting audit and current server submissions before uploading once under the user's standing authorization; then record the actual server score.

Small receipts are in [the evaluation folder](../../evals/2026-12-22-exp302/). Full raw shards, circuits and archives stay ignored under `tmp/exp302`.
