# Exp-258 — Public InvSqrt and Chemistry integration

Submitted **60222171** on 2026-12-21T13:50:11 UTC; the refreshed [status snapshot](../../evals/2026-12-21-exp258/submission.json) is **COMPLETE at 33.67782**, up from 33.65717 and matching the predicted displayed score. The [leaderboard download](../../evals/2026-12-21-exp258/leaderboard.json) timestamped 2026-12-21T14:29:13 UTC places Accelra at **353 of 5,355**, with leader 36.97325. The initial archive-audit projection remains labeled as a projection; this server result supplies the official score.

Source: varianceofx's [borrowed-carry/seven-controls refit notebook](https://www.kaggle.com/code/varianceofx/vqcc-borrowed-carry-seven-controls-refit), API last-run timestamp 2026-12-21T09:53:14.097 UTC. Its downloaded LICENSE is Apache-2.0. Only the InvSqrt and Chemistry artifact files were used; notebook code and the automatically downloaded log were not executed or inspected. Exact notebook version was not obtained; artifact hashes identify the inputs. This experiment integrates public work and does not claim to have invented either improvement.

InvSqrt SHA-256 `41ac27107e5494356d00fc8f5533ee6ef4729b0d3546183e10b5016c8806f18b`:

- [Upstream full receipt](../../evals/2026-12-21-exp258/invsqrt_upstream_full.json): PASS, 200,540,928 shots, cost 59893.773200875556 versus retained 60004.05626249892.
- [Independent local all-x receipt](../../evals/2026-12-21-exp258/invsqrt_local_all_x_one_shot.json): PASS on every x=1..3,133,452, **one shot per x**, batch size 196. This is a whole-input-domain check, not the standard 64-shot-per-x competition validation. Its cost is not used as a full benchmark estimate.
- [Local default](../../evals/2026-12-21-exp258/invsqrt_local_smoke.json) and [independent-salt](../../evals/2026-12-21-exp258/invsqrt_local_smoke_alternate.json) limited-domain receipts: PASS, x=1..19,600, 64 shots each (1,254,400 shots per run). Both are limited-domain checks.
- Both additional unchanged official full 64-shot-per-x local runs completed **PASS**, each on **200,540,928 shots**, with the matching circuit hash: [default salt](../../evals/2026-12-21-exp258/invsqrt_local_full_default.json), cost 59893.773200875556, and [independent salt](../../evals/2026-12-21-exp258/invsqrt_local_full_alternate.json), cost 59893.74790382995. The slight mean-cost difference comes from measurement sampling. These receipts completed after upload and independently confirm the retained component; they do not represent a new submission.

The new circuit uses 36 qubits, 33 rotations and static maximum 1,621 Toffolis, versus 1,780 previously. All local completed checks retain the worst error/tolerance of 0.9988234118645649 at x=484. The native mean executed counts, not static maxima alone, determine cost.

Chemistry NPZ SHA-256 `06e259ba9cfda30b26905149977e8ab8e0bf294247a00de488081d7c73e69e30` changes only `W` and `H2_I`. All angle words, vectors, tree edges and fixed shifts are exactly unchanged. We retain the original fifteen loaders. Our [full official Chemistry receipt](../../evals/2026-12-21-exp258/chemistry_local_full.json) passes all 78,016 shots at cost 244109870.41215408, versus 244110047.1322686. Its component identity matches the upstream receipt. Both errors remain below 20 mHa.

`build.py` locks the base archive and candidate hashes, checks all receipt identities and counts, verifies the staged NPZ and all fifteen loaders against the exact family we verified, streams every member through CRC checking and SHA-256 hashing, then independently reopens the resulting ZIP and checks every member. There are **18 members, exactly two replacements, and 16 unchanged member hashes**. The [audit](../../evals/2026-12-21-exp258/archive_audit.json) records archive SHA-256 `3b549f25fb1db100a34cba692a9bfccd67e9313a0950bc33e27ef9fde35d4a87`. Other archive members are copied unchanged for interoperability.

```powershell
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-258/build.py tmp/exp249/submission.zip tmp/public_safe_refresh/variance tmp/exp258_chem/full.json fresh_output
& tmp/github_publish/experiments/exp-258/launch.ps1 -Workspace (Get-Location).Path
```

The build example reproduces the archive in a fresh directory. The launcher specifically uses the already staged `tmp/exp258/inputs/invsqrt.kmb`; it does not select that reproduction directory. It uses immutable staged input, hidden processes, PID/start-time manifests and duplicate-process guards. Monitor actual PIDs plus matching UTC start times; blank files do not justify restarting a live run. Windows uses the official sequential fallback even though four workers are requested. Binaries, the 200 MB archive and process manifests remain ignored outside Git. Three daily submissions remained immediately after upload. The Top 1 objective remains unmet.
