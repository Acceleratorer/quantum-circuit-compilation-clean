# Exp-223 • Simultaneous extension test for InvSqrt switches

Run `python test_extend.py` and `python extend.py submission.zip 12 400` with the exp-208 hybrid. The latter uses exp-222 to generate 13-switch profiles and candidate transvections.

For a pair of classes whose remaining separating switches equal the rank of the known difference, the full difference cannot acquire any new image directions. Thus each missing column difference must belong to the span of the observed differences. Apply every annihilator of that span as a linear equation on the two completed maps. All pairs must admit the same completions.

The solver packs the right hand sides of ten systems into one integer. It inserts known rows in descending order of domain size. A contradiction on the new row's known prefix rules out that branch. Passing is necessary only. The test allows singular completions and ignores phase.

The independent enumeration agreed on 500 seeded three-bit instances (100 consistent, 400 inconsistent). In the [recorded run](../../evals/2026-12-20-exp223/summary.json) 12 distinct profiles visited 4,408 nodes and rejected 3,631 by linear inconsistency. Two profiles exhausted their moves after 117 and 291 visits. Ten reached the 400-node budget. The longest surviving prefix had two switches. Profile sampling shares the traversal RNG, so this is not a paired comparison with exp-222.

No complete circuit or submission was produced. The remaining profiles and larger search space have not been ruled out.
