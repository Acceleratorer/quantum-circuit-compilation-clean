# Exp-410: BM state to pivot stage, p=0

This experiment implements Exp-406's p=0 abstract code on the valid
`L=1, shift=4` BM branch:

```text
a = last, r = C1, t = r^2, u = r^3, flags = 000
```

All other checked BM states pass through unchanged.

## Result

- 768 BM states checked: 256 exhaustive embedded GF(4) prefixes and 512 GF(2^12) prefixes.
- 14 p=0 states matched the abstract code; the other 754 states were exact identity.
- Peak width: 78 qubits; 1,393 static paid Toffolis; 0 phase flips.
- The p=0-only composition with Exp-406's decoder round-tripped all 14 target prefixes, cleared all added wires, and had 0 phase flips at Q=78.
- Receipt and KMB digest: [`result.json`](result.json).

The branch selector for data work is `L0 & shift-high`. After moving `C1` and
`last` and computing the square and cube, `!L1 & !shift-low` uniquely selects
p=0 among the seven valid BM branch signatures and clears `L0` and
shift-high together. Two existing B1 bits are reused as dirty ancillas and
restored; the circuit allocates no extra qubits.

The intermediate flag area `added[24:27]` is zero for p=0 because its flags
are `000`. Exp-406's decoder flag area `added[27:30]` is also zero, so p=0
needs no flag relocation. The composition probe includes only p=0 target
states; it does not claim off-branch identity after the unconditional decoder.

## Run

```powershell
& 'D:\Code\Kaggle\competitions\Google Quantum AI\.venv\Scripts\python.exe' experiments\exp-410-p0-bm-state-to-pivot-stage\p0_stage.py
```
