# Exp-308: V11 InvSqrt integration, COMPLETE at 33.81236

Kaggle submission **60284485** is **COMPLETE at 33.81236**, confirmed by the 16:34:27 UTC API observation on December 22. This improves the previous 33.68499 by **0.12737**. The post-result leaderboard download places team ID 17349145 at **228 of 5,426**, with leader **36.97325**. Team identity is matched by ID; its current display name is AnhBaChaCu (previously Accelra). Top 1 remains unachieved.

Both own full local V11 checks subsequently complete PASS at **200,540,928 shots and 12,241 unique tasks each**, costs **59181.65408871519 / 59181.689304967906**. The strict validator reaggregates both raw results through the pinned official verifier, exactly reproduces the native metrics, and binds the proof to the submitted ZIP hash. [Full validation](../../evals/2026-12-22-exp308/full_validation.json) supplements the historical upload audit, whose `local_full_verification_complete=false` correctly describes the earlier upload time.

This experiment integrates only the benign InvSqrt artifact screened in exp-306, credited to [sssskilo's public V11 notebook](https://www.kaggle.com/code/wellkilo/lb-33-82498-vqcc-v11-inverse-square-root). Candidate SHA256 is `3366a5da95bb4a8001f0c694056252d2ff05eb66c43d5482131431588d046b0a`. It independently passes every legal input at one shot each and two limited-domain 64-shot checks. Native sequential/parallel and checkpoint-reuse metrics match exactly.

The portfolio uses the exp-287 baseline and preserves its other 17 members as opaque, byte-identical payloads. Only `invsqrt.kmb` changes. ZIP order, unique 18-member inventory, streamed CRC and every member hash are checked. The new ZIP SHA256 is `73d766435b3c32b88f16399316e98b63a4d9a1d5ee1d037a26b406bb0f7e4ceb`.

There are two explicit validation paths:

- `build_best.py` requires both own full-domain 64-shot runs to PASS 200,540,928 shots, all 12,241 task indices exactly once, and reaggregation by the pinned official verifier.
- `build_server_candidate.py` packages the completed all-x one-shot and two limited checks for direct authoritative Kaggle scoring while full local jobs continue. Its audit explicitly sets `local_full_verification_complete=false` and uses no full receipts. It independently reaggregates both bounded raw runs and the checkpoint-reuse run with the official verifier before packaging. No full verification receipt is manufactured.

The user has standing authorization for test submissions. The pre-upload API check confirmed best 33.68499 with no prior exp-308 submission. Kaggle accepted the upload on December 22 at 16:03:16 UTC and later returned the measured result above. The historical 33.81233019 projection from the one-shot cost remains labeled as an estimate. Notebook title 33.82498 is the author's portfolio claim. Exact source URL and artifact provenance are recorded in exp-306; no license declaration is inferred from a title or a missing metadata field.

`test_build.py` passes the full-receipt boundary and 14 invalid receipt cases. The pinned checkpoint scheduler and official verifier remain unchanged while jobs run. Small audit/submission evidence belongs in `evals/2026-12-22-exp308`; raw circuits, archives and full task shards remain ignored in `tmp`.

The status poller also has a regression check for CLI version banners, BOMs and quoted multiline CSV. An intermittent upgrade banner initially hid the CSV header; the parser now locates and validates the actual table before selecting the exact accepted ref. Missing observations never trigger a second upload. See [the archived server and leaderboard evidence](../../evals/2026-12-22-exp308/).
