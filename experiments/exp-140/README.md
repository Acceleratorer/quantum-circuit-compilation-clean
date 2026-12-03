---
id: exp-140
title: Audit JackVD derivative-quotient and public-waves DQI lead
task: dqi
date: 2026-12-03
status: closed_no_go_source_gate
---

# exp-140 — JackVD derivative-quotient and public-waves DQI lead

## Evidence

- Kaggle dataset: `jackvd/dqi-dual-moment-decoder` (license metadata: `other`). The refreshed dataset observation was around `2026-12-03 01:52 UTC`.
- Relevant archive: `dqi-derivative-quotient-and-public-waves.tar.xz`, SHA-256 `939f71bc34fa04d2daba1080083fccddf47f5909bba2a75884406fb9ffd79d70`, 1,304,456 bytes.
- Its public Q899 two-wave candidate reports Q=899, mean Toffoli `313,186.63731445314` on the default panel and `313,187.2215234375` on the matched panel. The circuit SHA-256 is `710960df781d936ed470e894d0a42b0dc438e7714c1ad55d04c4547829ce070`.
- Stock verifier receipts report 102,400 shots, zero value errors, zero phase errors, repetition factor `1.1912604648115832`, default cost `301,529,172,643.8008`, and matched cost `301,529,735,107.29926`.
- Against the refreshed public-manifest best of `305,027,519,333.88153`, the default candidate saves `3,498,346,690.08075` (`1.1469%`). Against the current derived source-owned tie target `255,525,221,514.83536`, it remains `46,003,951,128.96542` (`18.0037%`) high and needs a further `15.2569%` reduction from its default cost.

## Static method notes

The archive describes Boolean value propagation, predicate forwarding, dead-store elimination, read-only leaf lowering, and extra finalist waves on finite charts 3 and 12. It also documents derivative-quotient and half-degree Bézout amplitude-recovery experiments. These notes were read as text and receipt data only; downloaded Python, circuits, and generator sources were not executed or copied into this repository.

The referenced generator commit URL, `https://github.com/JackTVanDyke/cooperative-quantum-research/commit/ca43917985b4ef12fff4159ff0e273d56e131a18`, returned 404 through the available Git/API checks. No independently rewritten, source-owned implementation was produced in this experiment.

## Decision

`CLOSED_NO_GO_SOURCE_GATE`. Keep the measurements as public frontier context. Do not submit this archive and do not treat its score as prize-eligible evidence. Reopen only after an independently authored implementation passes the verifier and a resource screen near the `255.525B` common-R gate.
