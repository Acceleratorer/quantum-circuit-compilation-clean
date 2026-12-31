# Exp-384 — Four-symbol prefix code and BM state transition

## Result

Extending the Exp-381 code with raw `S3` gives the reversible 48-bit representation `(S0,S1/S0,S2,S3)` when `S0!=0`, and `(0,S1,S2,S3)` when `S0=0`. The classical decoder derives the state after `S2` from the first three code words, then applies one BM round using `S3`. It matches the reference BM model on all **256 GF(4)** four-symbol prefixes and **64 deterministic GF(2^12)** prefixes. The full BM state is injective over the exhaustive GF(4) sample (256 distinct states); no full-field injectivity proof is claimed.

The native reversible prefix codec uses **Q=86**, **237 paid Toffolis** for encode and **474** for encode plus decode. Scratch is clean and phase flips are zero. Beside the live 840-qubit syndrome bank, this local codec alone would bring the total to **878 qubits**, leaving 22 for all remaining transition work.

## Boundary

The code retains all **48 input bits**, so it does not compress the four-symbol prefix. The BM state transition is implemented and checked only as a classical function; no native circuit decodes that state or advances the full DQI recurrence. Therefore 878 qubits is only the prefix-code cost, not a claim that the four-symbol transition fits under 900 qubits. This experiment identifies no score improvement or submit-ready candidate.

## Reproduce

```powershell
..\..\.venv\Scripts\python.exe experiments/exp-384-dqi-prefix4-transition/prefix4_transition.py
```

The script writes the [evaluation receipt](../../evals/2026-12-31-exp384-dqi-prefix4-transition.json), a local copy beside this experiment, and two local KMB files. It reuses Exp-381's arithmetic helpers and Exp-045's BM state model.
