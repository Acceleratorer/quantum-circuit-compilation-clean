---
id: exp-453
title: V8 Adaptive V5 public archive audit
task: portfolio
tests: Kaggle CLI archive CRC and 18-member comparison; public notebook verifier log; leaderboard receipt
status: rejected_error_and_score
result: exact output archive fresh verifier GM 34.01885823; public audit reports one DQI value error
---

# Exp-453 · V8 Adaptive V5 archive audit

The public [VQCC_V8_Adaptive V5 notebook](https://www.kaggle.com/code/computationalphysics/vqcc-v8-adaptive?scriptVersionId=391841763) has a public leaderboard-row lead: `computational_physics` was at `34.07097`, rank `366 / 6,281` in the 12:52 UTC snapshot. That is only `0.00034` above V40 and still `4.52080` below the leader. Kaggle does not expose the submitted archive hash, so the row is not independently tied to the downloaded output below.

## Exact output and V40 comparison

Kaggle CLI pulled version `v5`. The notebook SHA-256 is `3526fecb099da087c68107469f0c29c5cd33e8a764a5aeec5ca1c39cafc4db09`. Its output archive SHA-256 is `7522894cda615252d30a814f74b8f46b929c2d9bf5bcc0a2e39c4f06091dc722` (227,787,617 bytes); ZIP CRC and all 18 members pass. Against V40 archive `e49888f4…`, 13 member payloads match and five differ: three chemistry angle files, `dfthcsos/submission.npz`, and `dqi.kmb`. The candidate DQI hash is `33443404d4d0cd505a82dc49025e24d9c677229c365162cf808dd8b35f7b78ca`.

## Verifier evidence and decision

The notebook log says the unmodified DQI verifier passed at cost `3.05623428e+11` and gives a fresh portfolio geometric mean of `34.01885823`. Its separate zero-failure frontier estimate is `34.07085754`. Areeb's [public audit](https://www.kaggle.com/code/areebbb/qai-hidden-costs-of-quantum-circuits-34-07097) reports one DQI value error and a local estimate around `34.019`. That is below V40's `34.0705384` local score. The candidate was rejected and not submitted.

The public leaderboard row and notebook output are recorded separately because server-side submission hashes are unavailable. The exact archive, notebook source and output log are in the ignored local `tmp/public-kernels/vqcc-v8-adaptive-v5/` directory. The [structured receipt](../../evals/2027-01-02-exp453-v8-adaptive-v5.json) pins the archive and member hashes.
