# Scratch prune — 2026-11-30

The workspace had accumulated downloaded public archives, private-kernel outputs,
compiled circuit binaries, and build caches outside the tracked source and receipts.
Those files are reproducible or already represented by hashes and verifier receipts.

The prune removes only ignored scratch paths:

- `tmp/github_publish/tmp/`
- `tmp/github_publish/kaggle/public/`
- `tmp/github_publish/kaggle/staging/`
- large sibling scratch trees under the workspace `tmp/` directory, while keeping
  `tmp/github_publish/` (the Git working tree)

Tracked source, `experiments/`, `evals/`, `log/`, `module/`, `milestone/`, `tests/`,
and Git metadata are kept. Re-downloads belong in ignored staging paths and should
be deleted after the corresponding receipt is recorded.
