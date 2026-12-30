# Exp-344: post-exp343 public scan

This audit checked the newest competition kernels and the refreshed public combo dataset after exp343.

- `kozykappa/34-03315-early-measurement-hybrid-dqi` and `manwithacat/the-real-150k-was-the-friends-we-made` reproduce exp343's three member hashes exactly.
- `mzishran/vqcc-multi-pass-ccx-compiler-inv-chem` exports the exp342 archive unchanged; its attempted inverse peephole pass was rejected after verifier timeout.
- `omralinovtllama/vqcc-43-inputs-that-rule-out-33-shortcuts` has a distinct inverse SHA `a57c3c…`; a limited official screen passes but costs `58503.5675`, above exp343's `58450.3802`, so it was not staged or submitted.
- `ghazarosbarseghyan91/vqcc-combo-candidates`'s current downloadable submission contains no new component bytes.

The authoritative incumbent remains Kaggle ref **60723824**, public score **34.03311**. Full details and hashes are in [`public_scan.json`](../../evals/2026-12-30-exp344/public_scan.json).
