# exp-370: partial two-symbol BM interface

This experiment keeps the 70-word syndrome bank and XORs only `C1`, `C2`, `L`, and shift after `S0,S1` into 28 output bits. It omits the 12-bit last discrepancy, which can be recovered from the still-live inputs as `S0` when nonzero, otherwise `S1` when nonzero, otherwise `1`.

Run from `tmp/github_publish`:

```powershell
..\..\.venv\Scripts\python.exe experiments/exp-370-dqi-prefix-no-lastdisc/prototype.py
```

The script checks 64 deterministic input pairs against the classical BM reference, then verifies syndrome restoration, clean outputs after a forward/inverse pass, and zero phase flips.

## Result

- Native KMB synthesis and all remaining prefix outputs pass the BM reference check.
- Forward/inverse cleanup and phase checks pass.
- Forward circuit: 899 qubits, 251 static paid Toffolis, 3,904 operations. It fits the 900-qubit cap by one qubit.
- Forward plus inverse: 899 qubits and 502 static paid Toffolis.

This is a partial two-symbol interface, not a full BM recurrence or decoder. The 70-symbol state recurrence, `D` and `H` construction, invalid-`D` identity extension, and Top-1 gate fit remain unverified.
