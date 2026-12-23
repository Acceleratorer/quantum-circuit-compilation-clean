---
id: exp-f166
title: Audit latest public borrowed-qubit frontier
task: portfolio
tests: []
direction: D-002
status: done
date: 2026-12-22
result: Public 33.68499 archive is reproducible as an attributed portfolio, but it is a borrowed public baseline and does not establish a source-owned Top-1 route.
---

# exp-f166 - Audit latest public borrowed-qubit frontier

## Hypothesis

The latest public 33.68499 notebook may expose a materially better inverse-square-root circuit that can be rebuilt from source and combined with the repository's retained DQI and chemistry components.

## Method

Using Kaggle CLI, I pulled the public source and metadata for `youdai0429/33-68499-quantum-verified-public-lab`, `kozykappa/vqcc-33-684990000067-lb-chemistry-fit`, and `atakanaldemir/qcc-one-borrowed-qubit-17-adders`. I inspected notebook source, lineage, archive hashes, verifier pins, and attribution text.

The youdai notebook declares the kozykappa and Atakan kernels as source dependencies. The Atakan notebook documents a one-borrowed-qubit, 17-adder inverse circuit and replaces only `invsqrt.kmb` while keeping the 900-qubit DQI decoder and 15 chemistry loaders unchanged.

## Evidence

- Kaggle leaderboard on 2026-12-22 shows public rank 1 at **36.97325**.
- The pulled youdai notebook declares both public kernel sources.
- The Atakan notebook pins the inverse member hash to `2dc42c7a14a29cb806efc456e1f0eee5ce9c2dc44d1471572c69fbb2ca1781a2` and states that DQI and chemistry members remain unchanged.
- The notebook credits Apache-2.0 sources and preserves NOTICE/LICENSE material.
- Kaggle output download was incomplete because `www.kaggleusercontent.com` timed out. No downloaded archive was accepted as a local verifier result.
- The notebook's reported public score is **33.68499**, below the live rank-1 score. It is a lead for reproducible inverse-circuit work, not a Top-1 candidate.

## Conclusion

Prediction partially held. The public source exposes a useful inverse-circuit construction and clean attribution chain, but the available evidence is insufficient for a source-owned submission. The next admissible step is to extract the generator and rebuild `invsqrt.kmb` locally, then run the official all-x verifier and the complete portfolio verifier before considering a submission.

## Status

- 2026-12-22: Kaggle metadata and source notebooks pulled with CLI.
- 2026-12-22: Public lineage and hashes audited.
- 2026-12-22: No build or submission. Next step is local source extraction and verifier run.
