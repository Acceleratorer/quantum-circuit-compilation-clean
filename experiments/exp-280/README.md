# Windows subprocess scheduling for the unchanged official InvSqrt verifier

`windows_runner.py` replaces only the imported official module's in-memory
`_run_parallel` scheduling function. It does not edit the verifier or modify
its validation, tolerance, chunk boundaries, random seeds, cost formulas, or
final aggregation. No configuration, dependency, service, or submission changes.

The parent invokes official `verify` normally. At its scheduling boundary it
starts separate Python interpreters, hidden with `CREATE_NO_WINDOW` on Windows.
Each recreates the same circuit, specification, salt/seed, and batch size, then
invokes unchanged official `verify`. Its local scheduling hook calls the
original nested `run_chunk(task)` for indices `i % workers == shard`. A private
exception exits before any partial official aggregation. Children write only
raw indexed chunk tuples, never a partial PASS.

The parent checks circuit serialization and file hashes, verifier and runner
hashes, full settings hash, task hash/count, shard identity, result structure,
and exact index coverage. Every index must appear once in its assigned shard.
Results are restored to original task order and returned to the parent
official verifier, which performs its unchanged aggregation and emits the
final metrics. A failed child or coverage check fails the whole run.

Only a fresh output directory is accepted. `manifest.json` records own-job
state, child PIDs, settings/task hashes, and validated coverage. It provides no
auto-resume, service, or adoption of other live processes. The parent waits for
its children and terminates/reaps them on errors. Shard logs contain failures.

Candidate KMB SHA256:
`2dc42c7a14a29cb806efc456e1f0eee5ce9c2dc44d1471572c69fbb2ca1781a2`.
Official verifier SHA256:
`ddef520dec6b68d1cf0a6f328ddd36d79eb84570b9192cf3f7acaf073f06733a`.

The bounded comparison uses `max_x=19600`, 64 shots/x, batch 256, and two
workers, first with the default salt and then `exp280-alternate`. Each compares
the complete official metrics dictionary against a sequential official run
using exact equality. **Both salts passed with exact equality of every metric.**
Both parallel runs validated all 77 task indices exactly once and completed
without child-log errors. Unit tests and Python compilation also passed.
The [bounded validation record](../../evals/2026-12-21-exp280/validation.json)
retains both complete comparison metrics and coverage manifests.
These are 1,254,400 shots per invocation. Subsequent full-domain jobs are
launched separately by exp-279 after review; they are not part of this bounded comparison.

```powershell
.\.venv\Scripts\python.exe tmp\github_publish\experiments\exp-280\test_windows_runner.py
.\.venv\Scripts\python.exe tmp\github_publish\experiments\exp-280\windows_runner.py bounded-test --circuit tmp\exp279\inputs\invsqrt.kmb --verifier tmp\competition_data_refresh\verifiers\invsqrt\verify_submission_invsqrt.py --output tmp\exp280\bounded --max-x 19600 --workers 2
```

Unit tests cover exact ordered merge and reject eleven malformed coverage,
fingerprint, or raw-result cases. Bounded evidence and individual job manifests
are under `tmp/exp280/bounded/`. A `run` CLI mode is provided for explicit future
invocation with `--max-x`, `--workers`, `--salt`, and a fresh `--output` directory;
no full-domain run is started automatically.
