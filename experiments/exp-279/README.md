# Exp-279 — Public borrowed-carry InvSqrt integration

Submitted **60229460** at 2026-12-21T16:46:26 UTC; the [server observation](../../evals/2026-12-21-exp279/submission.json) is **COMPLETE at 33.68119**, up from 33.67782. The [17:22:38 UTC leaderboard snapshot](../../evals/2026-12-21-exp279/leaderboard.json) places Accelra **303 of 5,358**, with leader 36.97325. The earlier projection was 33.6811982183, using the rounded displayed incumbent and upstream sampled cost. It remains recorded as a projection; the server result is authoritative. Top 1 remains unmet.

Source: Atakan Aldemir's [One Borrowed Qubit, 17 Adders](https://www.kaggle.com/code/atakanaldemir/qcc-one-borrowed-qubit-17-adders), last-run timestamp 2026-12-21T13:59:47.337 UTC, Apache-2.0. The exact notebook version was not obtained. The [source record](../../evals/2026-12-21-exp279/source.json) pins the downloaded archive, license and selected binary hashes. Only InvSqrt is replaced; notebook code and the automatically downloaded log were not executed or inspected. This integrates public work and does not claim to have invented the circuit.

Candidate SHA-256: `2dc42c7a14a29cb806efc456e1f0eee5ce9c2dc44d1471572c69fbb2ca1781a2`.

| Evidence | Scope / result |
| --- | --- |
| Upstream default full | PASS 200,540,928 shots; cost 59875.75300325285 |
| Upstream alternate full | PASS 200,540,928 shots; cost 59875.75123876017 |
| Independent local all-x | PASS x=1..3,133,452, **one shot per x**; not standard full validation |
| Independent local limited default and alternate | Each PASS x=1..19,600 at 64 shots/x, 1,254,400 shots |
| Independent local standard full default and alternate | Both PASS **200,540,928 shots** each; default cost 59875.75300325285, independent-salt cost 59875.76947873261 |

All completed receipts match the exact candidate hash. It retains 36 qubits and 33 arbitrary rotations, with static maximum 1,621 Toffolis. The measured mean, rather than static maximum alone, improves over retained cost 59893.773200875556. Both full upstream receipts retain worst error/tolerance 0.9988234118645649 at x=484.
The local default full metrics match every corresponding upstream default metric exactly. Both local runs validate all **12,241 original chunk tasks exactly once**, with empty error logs. See the [full-validation summary](../../evals/2026-12-21-exp279/local_full_validation.json), individual full receipts and task manifests.

The retained Chemistry cost 244109870.41215408 is better than the new source's Chemistry receipt 244110051.0912341, so the existing full-verified Chemistry family is copied unchanged. The [archive audit](../../evals/2026-12-21-exp279/archive_audit.json) checks all 18 members by CRC-complete streaming and SHA-256, then reopens and hashes the result. Exactly `invsqrt.kmb` changes; **17 member hashes remain identical**. Output archive SHA-256 is `0bdc8e2e1eb3b9eeb2925c90d6ba7bbe0e656fcc967c1f70b1ec02b2eabe0c7e`. Binaries remain outside Git.

The shared exp-249 builder now accepts keyword-only baseline/candidate pins and baseline score while retaining its historical defaults. A synthetic archive test verifies a single replacement, seventeen unchanged members, rejection of a wrong base and projection pricing. Exp-279 adds strict independent one-shot/all-x and two limited-domain receipt gates before calling it.

```powershell
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-279/test_build.py
& tmp/github_publish/experiments/exp-279/launch_checks.ps1 -Workspace (Get-Location).Path
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-279/build_current.py
& tmp/github_publish/experiments/exp-279/launch_full.ps1 -Workspace (Get-Location).Path
```

The staged immutable input is `tmp/exp279/inputs/invsqrt.kmb`. Existing nonempty receipts are preserved and accepted only after hash/shot checks; a live verification process prevents duplicate launches. Full runs use exp-280's reviewed subprocess scheduler, four shards each, with the default and `exp279-independent` salts. That scheduler reproduced the entire official metrics dictionary exactly in two limited-domain comparisons, restores all original chunks to their original order and leaves the official simulation/validation/aggregation unchanged. Full-run target: 200,540,928 shots each, 12,241 original tasks. Actual PIDs plus UTC start times are recorded locally. Blank receipts do not imply stopped jobs.

Submission used the two upstream full PASS receipts plus the independent local checks above while local full runs remained active. Both local full runs subsequently completed PASS. No duplicate archive is resubmitted merely because those runs completed.
