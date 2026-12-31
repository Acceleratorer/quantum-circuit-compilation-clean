# Exp-390 — four-symbol BM prefix continuation gate

## Result

The exact reversible history code `(S0, S1/S0, S2, S3)` for nonzero `S0` and `(0, S1, S2, S3)` otherwise can be extended with the next syndrome without losing history. Its pair multiplier is nonzero in both branches, so the inverse is exactly `(a, a*r, t, u)` when `a != 0`, and `(0, r, t, u)` when `a == 0`. The check exhausts all 1,024 five-symbol GF(4) sequences and 261 deterministic GF(2^12) sequences; each decoded history reproduces the same BM state after the next symbol.

This is an **invertible history code**, not a compact BM-state update. The full 70-word bank remains 840 qubits; reusing Exp-379's four-word pair codec needs 38 work qubits, for a conditional peak of 878, leaving 22 under the cap. It does not establish a DQI Toffoli reduction because the code keeps the raw prefix recoverable and does not build the BM transition circuit.

## Exact counterexample to dropping `B`

Over GF(2^12), prefixes `(1,0,1,1)` and `(1,1,0,1)` share `C=(1,1)`, `L=2`, `shift=2`, and last discrepancy `1`. Their backup polynomials differ: `B=()` versus `B=(1,)`. Appending the same `S4=0` gives discrepancies `0` and `1`, and different next states. Therefore the `C,L,shift,last-discrepancy` projection cannot replace the full state after raw prefix data is discarded.

## Resource boundary

The fixed-width complete state in Exp-375 is 78 bits. Allocating it beside all 840 input bits costs at least 918 qubits, above the 900-qubit limit. That is not a universal lower bound: an injective in-place state transform could overwrite the consumed 48 input bits, yielding a conditional floor of `840 - 48 + 78 = 870` before arithmetic scratch. Exp-379 only established full-state injectivity exhaustively over GF(4) and on 256 deterministic GF(2^12) samples; no full-field proof or four-symbol state encoder exists here. The conditional 870-qubit floor leaves 30 work qubits, so actual synthesis remains a separate gate.

## Reproduce

```powershell
..\..\.venv\Scripts\python.exe experiments\exp-390-bm-prefix-extension\prefix4_transition.py
```

The run writes [`evals/2026-12-31-exp390-bm-prefix-extension.json`](../../evals/2026-12-31-exp390-bm-prefix-extension.json). No native circuit, full verifier, or Kaggle submission was run.
