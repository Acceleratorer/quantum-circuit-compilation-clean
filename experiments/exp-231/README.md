# Exp-231 • Borrowed scratch cost ledger for InvSqrt

Run `python test_dirty.py` and `python price_dirty.py submission.zip` with the exp-208 hybrid. The screen uses the basis-state simulator audited in exp-225.

A clean temporary AND can control commuting involutions, then be measured and phase-corrected. With a borrowed wire d of arbitrary initial value, apply the controlled involution from d, toggle d by a AND b, apply it again and restore d. Because the controlled action squares to identity, the two appearances of the original d cancel. The borrowed wire is restored. This uses two CCX computations instead of one. Other patterns require separate derivations.

The test uses an X action on one target and a Z action on another. It enumerates all 32 input combinations, including both values of d, repeated four times with measurement randomness. Both implementations produce the same expected basis state and phase, restore the borrowed data and match their one-versus-two CCX counts.

The [resource ledger](../../evals/2026-12-20-exp231/summary.json) records gate activation counts on 65,536 uniformly sampled legal inputs with random measurement outcomes. The baseline cost 60,049.040911 at 36 qubits permits less than 47.658 additional mean Toffoli equivalents at 35 qubits. The observed mean CCX count targeting q35 alone is 95.886. Charging one additional copy for each gives cost about 61,737 before any additional changes or savings.

This ledger holds the rest of the cost fixed. It neither derives a replacement for every q35 use nor accounts for feedback that a different algorithm might remove. It rejects this literal duplication budget, without establishing a bound on borrowed-wire compilation, q35 removal or 35-qubit inverse circuits in general. The baseline cost uses its full verifier draw, while the extra-copy estimate uses this smaller draw. No full circuit was rewritten or submitted.
