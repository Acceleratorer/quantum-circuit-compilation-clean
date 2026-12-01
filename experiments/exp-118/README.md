---
id: exp-118
title: Audit Q831 public lead provenance
task: dqi
date: 2026-12-02
status: closed_no_go_pinned_old_dqi
---

# exp-118 — Q831 lead audit

The public kernel 	oshiaki517/qv2-beat-1-h8-search-private-dqi-q831 was pulled with Kaggle CLI. Its notebook has no executed outputs, no dataset or kernel sources, and its declared DQI stage is the existing Matt Liston compiler on Syed Asad Ali's version-12 source. The notebook pins DQI SHA-256 3c03fa53dd86be8e2ea3caa5d37597d371bc49426605a57a6ae8d31adc3c2ef3, which is the already measured exp-089 QV2 circuit.

The title's Q=831 claim is therefore not independently verified and does not provide a new source-owned generator. The current common-R gate remains about 257.362B; the retained source baseline still needs roughly 57,861 mean-Toffoli reduction at Q <= 900.

Decision: reject this lead for build or submission.

See [
eceipt.json](receipt.json) and [vals/2026-12-02-exp118-q831-lead-audit.json](../../evals/2026-12-02-exp118-q831-lead-audit.json).
