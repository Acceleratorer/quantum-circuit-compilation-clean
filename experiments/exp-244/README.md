# Exp-244 — Chemistry loader seeds at higher compiler effort

Exp-234 rebuilt the unchanged Chemistry table with the public ThemBones compiler at seed zero and effort one, producing 3,612 Toffolis per pass versus the retained 3,220. This run tests seeds 0–3 at effort four for each of the 15 slots, retaining the parent circuit whenever no generated circuit is cheaper.

```text
python seeds.py submission.zip KIT output 0,1,2,3 4
python seeds.py submission.zip KIT output_lb5 0,1 4 5
python test_resume.py submission.zip KIT output
```

Use exp-240 as the archive, and set KIT to BLTC's `python/bltc` directory. The source is the unmodified Apache-2.0 ThemBones compiler credited by BLTC to team ThemBones, Kaggle dataset `danishlynxthembones/vqcc-thembones-milestone-generators` v2. BLTC checks its SHA-256 `b183352b347455bd121c2e3cd5587f72b82ebfb1c94b0ccce494c5c16465f04f` before loading it. Brot seven, batch five and four low address bits match the exp-234 control.

The four-bit search completes 60 compile/replay checks in about 264 seconds. The best rebuilt slot combination totals **3,608 Toffolis**, compared with 3,612 at seed zero/effort one and the retained **3,220**. No slot improves on its parent. This separates a real four-gate compiler-search saving from an improvement over the submitted family, which it does not provide.

A first-slot split diagnostic rejects three low address bits: it requires 144 high monomials with 82 cache slots. Five low bits fit, with infrastructure cost 58 versus 80 at four low bits and the same 30 mixed columns. This motivates the second command, testing seeds zero and one at effort four with five low bits. The diagnostic is not itself a circuit cost or proof of an improvement.

The five-bit search completes all 30 compile/replay checks, with best rebuilt slot combination **5,481 Toffolis**. Lower infrastructure cost does not compensate for its larger product decomposition. Again no slot improves on its parent. Across both runs all 90 generated circuits pass exact replay, and both selections retain the original **3,220** Toffolis per pass. The independent [artifact comparison](../../evals/2026-12-20-exp244/artifacts.json) checks all 16 Chemistry files in each output family against the source archive: every file is byte-identical, and every selected loader hash matches its recorded value. No replacement archive is submitted and a duplicate full official run is unnecessary for these identical families.

Each generated circuit is checked with BLTC's exact replay in both directions over every legal address, including phase and scratch checks. Kickmix independently checks the Toffoli count against the compiler count, and width must stay within 128. A circuit is selected only if its count strictly improves on the parent slot. The selected circuit's SHA-256 is recorded. The coefficient NPZ is copied byte-for-byte. A separate smoke check verified the KMB stream serialization roundtrip used to save a winning circuit.

The five-bit process exited abnormally with Windows code 1073807364 after eight checkpointed slots. The script now resumes an existing running checkpoint after checking compiler/configuration equality, NPZ identity, contiguous slot indices, saved circuit hashes and complete exact-replay records. It checks parent counts before skipping completed slots. The resumed run starts at slot eight (zero-based); only an unfinished slot is recomputed. Timing for resumed runs separates the final session from the sum of recorded completed-trial durations, without claiming to measure lost work.

`test_resume.py` uses a completed checkpoint to verify hash-checked reuse and rejection of a changed seed configuration, without changing the checkpoint metadata. This check passed on the completed four-bit run. The interrupted five-bit run independently exercised actual resumption after eight completed slots.

The [four-bit record](../../evals/2026-12-20-exp244/four_bits.json) and [five-bit record](../../evals/2026-12-20-exp244/five_bits.json) contain seed counts and exact-replay results, selected circuits and compiler provenance. The status field distinguishes a running checkpoint from a completed family. This is a bounded seed/effort search, without a synthesis optimality claim. Generated artifacts stay outside Git. A complete official Chemistry verification is required before submitting any family with replaced circuits; unchanged parent circuits retain their existing full verification receipt.

During this experiment Kaggle completed exp-240 submission 60177663 at displayed score 33.64876. A [fresh leaderboard snapshot](../../evals/2026-12-20-exp244/leaderboard.json), timestamped by Kaggle at 2026-12-20T18:30:44, places Accelra at 387 of 5,315 with the leader at 36.97325. These snapshots do not establish a score change attributable to this loader search.
