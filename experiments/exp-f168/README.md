---
id: exp-f168
title: Attempt full public frontier archive retrieval
task: portfolio
status: done
date: 2026-12-22
result: Kaggle output retrieval reached 136 MB of a 160 MB archive but timed out repeatedly. Partial file is invalid and was rejected.
---

# exp-f168 - Attempt full public frontier archive retrieval

## Hypothesis

The public youdai 33.68499 kernel output might be downloadable and independently verifiable as a complete portfolio archive.

## Method

Used `kaggle kernels output youdai0429/33-68499-quantum-verified-public-lab` with resume attempts. Retrieved `results.json` and `NOTICE`. The 160 MB `submission.zip` repeatedly timed out during transfer. The final partial file was checked with Python `zipfile` and rejected as an invalid ZIP.

## Evidence

The kernel's published `results.json` reports inverse cost 59855.503683208815, DQI cost 304972132671.94635, and chemistry cost 244109870.14289638 after a tiny reduction. These are kernel-reported values only. The partial archive has SHA-256 `df07156beb43781d2bca9780bab1ae920e67122e657f34c520cb07f764a30202` at 136314880 bytes and is not a valid ZIP.

## Conclusion

Archive verification was not achieved. No member hash, official full verifier receipt, or submission candidate was accepted. The lead remains a public reference only.

## Status

2026-12-22: Output retrieval attempted and resumed. Invalid partial archive rejected. No submission made.
