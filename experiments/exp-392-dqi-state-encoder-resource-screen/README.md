# Exp-392 — four-symbol BM state encoder resource screen

## Result

This screen measures exact Kickmix primitive costs and compares them with the Q=78 target implied by Exp-391. It does **not** synthesize a reversible map from the 48-bit four-symbol prefix into the 78-bit BM state.

The existing GF(2¹²) helpers measure 42 paid Toffolis for a clean field product, 66 for a clean inverse, and 21 for a zero predicate with its AND ladder uncomputed. A standalone inverse followed by its repository erasure peaks at 31 additional qubits beyond its input. The existing Exp-381 in-place pair codec measures Q=74 and 237 paid Toffolis for 36 prefix bits, with 38 additional qubits at high water. These existing schedules therefore do not meet the 30-qubit extra-width budget of the four-symbol state target.

A hand-counted BM subtotal is **618 paid Toffolis** for one pass of eight general field products, three inverse calls, and four zero-predicate computations with their AND ladders cleaned. Separately erasing all four flags adds **84T**; erasing three inverse outputs with the measured 45T erasure each adds another **135T**. Under those assumptions the subtotal becomes **837T**. All figures omit branch-controlled state updates, live old-C snapshots, other intermediate cleanup, and the reversible overwrite schedule. None is a gate-cost upper bound, Q estimate, or evidence the encoder fits.

## Boundary

No impossibility proof exists. A bespoke schedule could reuse output state fields as workspace and might fit within the 30-qubit allowance. This experiment establishes no native encoder, no full DQI recurrence, and no score improvement.

## Reproduce

Run from `tmp/github_publish`:

```powershell
..\..\.venv\Scripts\python.exe experiments\exp-392-dqi-state-encoder-resource-screen\resource_screen.py
```

The script writes the [evaluation receipt](../../evals/2026-12-31-exp392-dqi-state-encoder-resource-screen.json). Primitive measurements use the tracked Kickmix `field.py` and `division.py` helpers.
