# exp-204: zero-error DQI with December 20 public component improvements

Date: 2026-12-20

This hybrid combines exp-203's `16df213c…` DQI with the InvSqrt and chemistry members from [KozyKappa's public kernel](https://www.kaggle.com/code/kozykappa/vqcc-33-6470800742-lb-chemistry-refinement). The source archive projected `33.64708`; this hybrid has a separate cost-ratio projection and needs Kaggle's terminal measurement.

## Archive and provenance

- Local path: `tmp/dec20_hybrid/submission.zip`
- SHA-256: `9172f8129f96d2025e1fefdc8fdeff37c02e2f208fc4da5bb0360f1f1eed69c1`
- ZIP members: 18; CRC: PASS
- DQI: `16df213c902d7e8d36fea9ea3435459aa7a181e3c83b9402dd0f7e82dff274d6`
- InvSqrt: `6b4fea0dd9f213401097b9ac8caee5293ed24acb5604a502c2dee14a98b92d42`
- Chemistry NPZ: `1c5364527d422b65eb8f27e00b7be2fdb1f258fb432b0a6333e5052a39a54294`
- Build recipe: `tmp/dec20_hybrid/build.py` (local staging; source ZIPs remain outside Git)

## Independent component evidence

- DQI: exact exp-198 member with two official 102,400-shot zero-error PASS receipts; best local cost `304974183798.0585`.
- InvSqrt: official PASS receipt from `kutomiy`, cost `60058.02409431228`.
- Chemistry: KozyKappa's official `dfthcsos/verify.py` PASS, cost `244110051.09578738`, including salt `777` check.
- Cost-ratio projection anchored to exp-203 local GM: `33.64669786075`.

## Kaggle

Submitted as ref `60160007` on 2026-12-20 09:42:29 UTC. Initial status: `PENDING`. The previous own terminal best is `33.64372`; no public score is attributed to this hybrid until Kaggle returns a terminal result.
