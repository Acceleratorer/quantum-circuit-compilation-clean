# 2026-11-30 — exp-103 Maoxin 37-qubit public-kernel audit

- Source: `maoxin123/qcc-33-314-37-qubit-invsqrt-at-60-639`.
- Input: downloaded notebook only, staged outside Git at
  `D:\qccaudit\maoxin\qcc-33-314-37-qubit-invsqrt-at-60-639.ipynb`.
- Command: `py -3.14 experiments/exp-103/audit_public_kernel.py <notebook> --output evals/2026-11-30-exp103-maoxin-37q-audit.json`.
- Notebook SHA-256:
  `7debc4b58d33f225a3205fa420084bfe748603a459e1eab864ef4bafb212c523`.
- Method: JSON and AST/source inspection only; no notebook cell, downloaded
  artifact, circuit, or verifier was executed.
- Result: the inverse is embedded and hash-checkable, while DQI, 15 chemistry
  loaders, and `submission.npz` are selected by pinned hashes and copied into
  the output. No editable DQI or chemistry generator is present.
- Decision: close as measurement-only and score no-go; do not submit.
