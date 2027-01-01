# Exp-406: Pivot-code decoder route

This experiment tests a decode-first route for the four-symbol BM encoder. It provides an in-place, Q=78 decoder from Exp-393's all-domain pivot-ratio code back to the four original GF(2^12) symbols.

The circuit converts each trailing ratio `Rj` to `a*Rj` in place. It computes the product into a temporary field word, streams the pivot value `a` to `1/a`, uses that inverse to erase the old ratio, then reverses the streamed inverse. It finally moves `a` across the leading zero words and recomputes the cumulative zero flags to clear the pivot metadata.

The receipt is [`result.json`](result.json):

- Q=78, with 13 borrowed qubits for streamed inverse and 22 for inverse reversal.
- 2,734 static paid Toffolis.
- 256 embedded GF(4) prefixes plus 512 deterministic GF(2^12) prefixes decode correctly.
- The closed-form BM-state-to-pivot-code formulas also match all 768 BM-model states.
- All added wires return to zero and phase flips are zero.

The quantum circuit stops at pivot-code decoding. A reversible BM-state-to-pivot-code stage is still needed to make this a complete BM-state decoder and, by reversing it, a complete BM encoder.

## Reproduce

```powershell
.\.venv\Scripts\python.exe experiments\exp-406-pivot-code-decoder\pivot_code_decoder.py
```

The script writes its KMB circuit and JSON receipt beside itself.
