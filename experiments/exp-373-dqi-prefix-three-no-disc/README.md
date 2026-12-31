# exp-373: partial three-symbol BM interface

This experiment keeps the 70-word syndrome bank and XORs `C1`, `C2`, `L`, and a compact `shift - 1` encoding after `S0,S1,S2` into 28 output bits. It omits `C3` and last discrepancy; both remain recoverable classically from the live three-word prefix. The omitted `C3` is `S2` only when `S0=S1=0`, otherwise zero.

Run from `tmp/github_publish`:

```powershell
..\..\.venv\Scripts\python.exe experiments/exp-373-dqi-prefix-three-no-disc/prototype.py
```

The script compares 64 deterministic inputs with the classical BM model and checks forward/inverse output cleanup, syndrome and scratch restoration, and phase cleanup.

## Result

- Native KMB synthesis and all 28 retained bits pass the BM reference check.
- Forward/inverse cleanup passes; no scratch remains dirty and no phase flips were observed.
- Forward circuit: 900 qubits, 695 static paid Toffolis, 13,181 operations. It meets the 900-qubit cap exactly.
- Compared with exp-370, this adds one qubit and 444 paid Toffolis.

This remains a partial prefix interface, not a full BM recurrence or decoder. The 70-symbol recurrence, `D` and `H` construction, invalid-`D` identity extension, and Top-1 gate fit remain unverified.
