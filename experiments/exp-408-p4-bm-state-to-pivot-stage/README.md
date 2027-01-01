# Exp-408: BM state to pivot stage, p=4

This experiment implements the reversible all-zero p=4 branch (`L=0`,
`shift=5`) of Exp-406's BM-state to pivot-ratio-code map. It leaves every
other checked valid BM state unchanged.

## Result

- 768 states checked: 256 exhaustive embedded GF(4) prefixes and 512 GF(2^12) prefixes.
- Both p=4 rows matched Exp-406; the other 766 states were exact identity.
- Peak width: 78 qubits; 25 static paid Toffolis; 0 phase flips.
- The KMB digest and full receipt are in [`result.json`](result.json).

The circuit writes abstract pivot flags into `added[24:27]`, the former
linear field. Exp-406's decoder reads them from `added[27:30]`, so a reversible
flag relocation is still required before direct decoder composition. This
experiment verifies the branch map and intermediate layout only.

## Selector cleanup

The valid-state shift-high selector also needs to become zero in the
intermediate output layout. A controlled swap under `!L1` swaps it with `L0`:
the p=4 state becomes `(L0, shift-high)=(1,0)`, while the p=0 state has `(1,1)`
and stays unchanged. A second swap uses `L0 & !shift-middle` to swap `L1` with
shift-low. The extra shift-middle condition excludes the otherwise colliding
`L=3, shift=2` state.

The remaining p=4 predicate is `(L0,L1,shift-low,shift-middle)=(1,1,0,0)`.
Two 4-control X operations set flag 2 and clear the fixed `last=1`. Their
decomposition borrows two B1 bits as dirty ancillas and restores both exactly;
no extra qubits are allocated. The selector is valid only on the seven
four-symbol BM-state branches in this experiment.

## Run

```powershell
& 'D:\Code\Kaggle\competitions\Google Quantum AI\.venv\Scripts\python.exe' experiments\exp-408-p4-bm-state-to-pivot-stage\p4_stage.py
```

This is the p=4 branch only; it does not compose p=3 or implement p=0, p=1,
or p=2. The branch stages also have not been composed with Exp-406's decoder.
