# Exp-208 • Areeb InvSqrt on the exp-205 portfolio

The [KozyKappa archive](https://www.kaggle.com/code/kozykappa/vqcc-33-6470800742-lb-chemistry-refinement) scored 33.64708 in exp-205. This experiment replaces only invsqrt.kmb with the output of [Areeb Ali's notebook](https://www.kaggle.com/code/areebbb/qai-hidden-costs-of-quantum-circuits-33-64823). Keep the donor LICENSE and NOTICE with the downloaded source.

Run `python experiments/exp-208/build.py base/submission.zip donor output/submission.zip` with the downloaded notebook outputs. The destination must be new. The script checks both donor receipts, compares all 18 members by SHA-256, and checks ZIP CRC. The [evaluation record](../../evals/2026-12-20-exp208/summary.json) includes the submitted archive digest.

Areeb's two full verifier runs reported 60,049.04 and 60,048.99 for InvSqrt. Using 33.64708 × (60058.02409431228 / 60049.04091136321)^(1/3) gives 33.64876 before leaderboard rounding and verifier variation. Kaggle accepted ref 60166101 on 20 December 2026.

Kaggle completed ref 60166101 at **33.64876**, a gain of 0.00168 over exp-205. Accelra ranked 361 of 5,293 just after scoring and 377 of 5,296 in the 13:55 UTC download.
