# Exp-307: Atomic InvSqrt task-prefix checkpoints

The exp-280 scheduler is preserved unchanged. This separate scheduler adds an atomic checkpoint every 32 completed tasks per shard. Each checkpoint binds the circuit, official verifier, exact runner bytes, settings, salt, domain, worker count, shard and full task list. A resumed prefix must be ordered, contiguous for that shard and contain structurally valid finite results. Final aggregation retains the original exact complete-coverage checks and calls the unmodified official verifier's aggregation.

`--checkpoint-from` reads snapshots from an earlier matching run into a **fresh output directory**. It never overwrites or automatically restarts an earlier job. Changed settings, worker count or runner bytes reject reuse. Preserve old files and check live OS processes before choosing to restart an interrupted run. Existing exp-302 jobs continue with their original pinned scheduler.

`test_checkpoint.py` simulates interruption after a checkpoint, proves already persisted tasks are skipped on resume, and rejects eight corrupted/mismatched prefixes. It passes. The real bounded comparison on V11 (sequential versus two workers, both salts, entire metrics dictionary) is currently pending; full verification must not rely on this scheduler until that comparison passes. No full-domain receipt or submission is claimed here.
