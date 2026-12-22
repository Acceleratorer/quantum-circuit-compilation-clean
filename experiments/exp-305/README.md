# Exp-305: Bounded wider-block relation growth and repair

The reviewed Apache-2.0 Chemistry engine extension runs against exp-304's four-coordinate partition, pinned source table and unchanged loader core. Seed zero starts from the default relation dimensions and may grow/repair up to 80 levels, with a strict 180-second process budget. Process-local settings cap scan candidates and random growth/swap work; no upstream source or global configuration changes.

The first attempt stops before pricing because a Numba cache created under a dynamically loaded module cannot be imported. That is an environment/cache failure, not a circuit failure. The corrected attempt uses its own process-local `NUMBA_CACHE_DIR` and preserves the original attempt. It completes four growth steps (total codimension 60 to 64, pricing 195 to 193), then reaches the 180-second budget during the next step. The last completed model total is 273 including infrastructure, above the parent 244. No plan is emitted, verified, adopted or submitted. A timeout does not exclude better relation spaces.

The [small evaluation records](../../evals/2026-12-22-exp305/) preserve completed steps and process termination. Licensing/provenance are recorded in exp-300 and exp-302. A fresh output directory is required for every attempt.
