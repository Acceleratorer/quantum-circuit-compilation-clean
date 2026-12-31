# exp-367: two-symbol BM prefix

This prototype keeps the 70-word syndrome bank and XORs the standard BM state after `S0,S1` into 40 output bits: `C1`, `C2`, `L`, shift, and last discrepancy. It is a component check; it does not construct the full locator `D` or frame `H`.

Run from `tmp/github_publish`:

```powershell
..\..\.venv\Scripts\python.exe experiments/exp-367-dqi-prefix-prototype/prototype.py
```

The script compares 64 deterministic inputs with `experiments/exp-045/bm_state_model.py`, then checks syndrome restoration, clean XOR outputs after a forward/inverse pass, and phase cleanup.

## Result

- Native KMB synthesis and the 64-case BM prefix check pass.
- Forward/inverse cleanup and phase checks pass with zero observed phase flips.
- Forward circuit: 911 qubits, 264 static paid Toffolis, 3,929 operations. The 900-qubit cap fails by 11 qubits.
- Forward plus inverse: 911 qubits and 528 static paid Toffolis.

The full 70-symbol state recurrence, `D` construction, `H` construction, invalid-`D` identity extension, and a circuit within the qubit cap remain unverified.
