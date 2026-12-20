# Exp-239 — Bank-wide Chemistry angle bit flips

Search the exp-208 Chemistry words with the exp-216 44-column weights held fixed. A move XORs one bit of one angle column across every legal address in a 16-address bank. Banks 5 through 76 leave the one-body rows untouched. Bank-only XORs preserve all mixed XOR cells, including the partial final bank.

`banks.py` screens grouped covariance changes using a Frobenius/Cauchy lower bound, then evaluates survivors exactly and greedily rechecks any improving moves against the current residual. It checks the reconstructed residual and mixed-cell invariance after each sweep.

```text
python test_banks.py
python test_banks.py submission.zip verifiers/dfthcsos exp216.npz
python banks.py submission.zip verifiers/dfthcsos exp216.npz low.npz 2
python banks.py submission.zip verifiers/dfthcsos exp216.npz high.npz 1 3,4,5,6
```

Use two OpenBLAS threads for these recorded runs. Bits 0–2 cover 16,200 attempted moves; bits 3–6 cover 21,600. The first report predates explicit attempted/no-effect counters, so its attempted count is derived from 72 banks × 75 columns × 3 bits. The second report records 72 numerically ineffective moves. Neither run has an exact survivor or accepted change. Both stop after the first sweep at 0.020545881146715357 Ha, above the 0.020 Ha accuracy gate. This tests single moves at fixed weights, without establishing an optimum under joint moves or weight refits.

The test compares 100 random grouped updates and their bounds with direct dense algebra, and checks mixed cells across reference, full and partial banks. Three real-data updates also agree with dense reconstruction to the asserted tolerance. Raw reports and real checks are in [the evaluation directory](../../evals/2026-12-20-exp239). No new loader or submission was produced.
