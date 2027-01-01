# Exp-407: BM state to pivot stage

This experiment implements the reversible p=3 branch of Exp-406's BM-state to
pivot-ratio-code map. It leaves every other checked BM state unchanged.

## Result

- 768 BM states checked: 256 exhaustive embedded GF(4) prefixes and 512 GF(2^12) prefixes.
- 4 p=3 states matched Exp-406's pivot code; the other 764 states were exact identity.
- Peak circuit width: 76 active qubits (48 code words plus 30 reserved added wires gives a 78-qubit budget).
- Static paid Toffolis: 24; phase flips: 0.
- Result receipt and circuit digest: [`result.json`](result.json).

The circuit writes the abstract pivot flags into `added[24:27]`, the former
linear field. Exp-406's decoder reads them from `added[27:30]`, so a reversible
flag relocation is still required before direct decoder composition. This
experiment checks the branch map and intermediate layout only.

## Run

```powershell
& .\.venv\Scripts\python.exe experiments\exp-407-bm-state-to-pivot-stage\p3_stage.py
```

## Remaining work

- p=0 (`L=1, shift=4`) needs the polynomial products for `r^2` and `r^3` plus cleanup.
- p=1 (`L=3, shift=1`) needs division by `C3` and cleanup.
- p=2 (`L=2, shift=2`) needs coefficient products and division by `q`.
- p=4 (`L=0, shift=5`) maps to the zero code. The current obstacle is clearing its shift-high-bit selector while keeping the circuit identity on the other valid BM branches.

This is a measured branch stage, not a complete BM-state-to-code bridge. Its
selectors rely on valid four-symbol BM states and are not specified for
arbitrary 78-bit inputs.
