# Exp-206 • Can one rotation be removed from exp-205?

The [screen](../../evals/2026-12-20-exp206/summary.json) rejected all 33 single deletions and 528 replacements of two rotations with a single rotation controlled by their XOR. No submission was made.

Run `python experiments/exp-206/rotation_screen.py path/to/submission.zip` from the repository root with Kickmix, NumPy and SciPy installed. Supply the unchanged [exp-205 archive](../exp-205/README.md). The script checks the InvSqrt digest before tagging the 33 non-Clifford, non-T rotation controls with distinct binary phase weights. The remaining phases are multiples of one eighth of a turn.

The reconstructed worst error divided by tolerance was 0.99882341183 across 3,133,452 inputs, matching the parent verifier receipt within 4e-11. The linear program refits all remaining angles on the 512 inputs with least slack. Infeasibility on that subset rules out a local fit on the full set under the same assumptions.

This is a numerical screen using one measurement trajectory per input, rounded phase coefficients and fixed phase wraps. It permits an XOR even if the controls are unavailable at the same time. It does not exclude changes to the arithmetic, new control functions or different wraps. A survivor would require full official verification.
