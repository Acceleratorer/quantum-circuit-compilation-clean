---
id: exp-137
title: Public 33.62285 candidate with 3fb3bafb DQI
task: portfolio
competition: google-verifiable-quantum-circuit-compilation
date: 2026-12-03
status: submitted_pending
submission_ref: 59272114
claimed_public_score: 33.62285
---

# exp-137 — 3fb3bafb DQI swap

This candidate is the newer public archive emitted by `ozertuu/google-quantum-ai-vqcc-33-62285-sota-apex`. It keeps Aaron Flouro's `19ac00a3` inverse square root and 15 chemistry loaders, but swaps the DQI member to `3fb3bafb` and its paired chemistry table to the public archive emitted by that kernel.

## Artifact

- Local archive: `tmp/new_kernel_outputs/ozertuu/submission.zip` (staged outside this repository)
- Archive SHA-256: `6e1e54f710a54b072a619a053ab92e38b32876c89919679b326b15e4c22e400d`
- ZIP members: 18
- ZIP integrity: `zipfile.testzip() == None`
- `invsqrt.kmb`: `19ac00a3612d1d20489b842bd9b4796d2a7f8e174d67fe924612db7b58aca7e1`
- `dqi.kmb`: `3fb3bafb43fe78f55c2d3f8b8ca996dd20738f177992cef3fca227b481ffcc0f`
- `dfthcsos/submission.npz`: `91b65cdf2beee3c2bde8e87c240db34b4f686a9f6d7e056a607df4c1be6c7167`
- Claimed upstream public score: `33.62285`
- Kernel provenance: `ozertuu/google-quantum-ai-vqcc-33-62285-sota-apex`

The kernel's downloaded receipt reports local default-salt verifier GM `33.5715476613`; the title's `33.62285` is treated as a public-LB claim until Kaggle returns our terminal score.

## Kaggle submission

- Account: `accelra`
- Submission ref: `59272114`
- Initial status: `PENDING`
- Remaining daily submissions immediately after upload: 2
- Submitted: `2026-12-02 21:?? UTC` (Kaggle CLI accepted the upload; exact timestamp is read from the submission poll)

## Decision

This is the only next candidate worth a submission slot because its DQI member differs from exp-136. Do not submit the same archive again.
