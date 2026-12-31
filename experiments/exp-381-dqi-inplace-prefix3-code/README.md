# exp-381: three-symbol in-place BM prefix code

## Result

Encode the first three GF(2^12) symbols as

```text
(S0, S1 / S0, S2)   when S0 != 0
(0,  S1,      S2)   when S0 == 0
```

The first two words reuse exp-379's reversible BM pair code. `S2` remains as a 12-bit residual, so the complete three-word prefix is restored by the inverse map. The encoded triple also determines the full Berlekamp–Massey state after processing `S2`.

## State reconstruction

BM coefficient tuples omit the fixed constant coefficient and trim trailing zeroes. For code `(a, r, t)`:

- `a=0, r=0, t=0`: `C=()`, `B=()`, `L=0`, shift `4`, last discrepancy `1`.
- `a=0, r=0, t!=0`: `C=(0,0,t)`, `B=()`, `L=3`, shift `1`, last discrepancy `t`.
- `a=0, r!=0`: `C=(t/r,r)`, `B=()`, `L=2`, shift `2`, last discrepancy `r`.
- `a!=0`: set `d=t+a*r^2`. If `d=0`, `C=(r)`, `B=()`, `L=1`, shift `3`, last discrepancy `a`. Otherwise `C=(r,d/a)`, `B=(r)`, `L=2`, shift `1`, last discrepancy `d`.

All tuples above are trimmed as required. The state decoder was checked on all 64 GF(4) triples and 64 deterministic GF(2^12) prefixes against `experiments/exp-045/bm_state_model.py`.

## Circuit check

Run from `tmp/github_publish`:

```powershell
..\..\.venv\Scripts\python.exe experiments\exp-381-dqi-inplace-prefix3-code\inplace_codec.py
```

The script writes the KMB encode and roundtrip circuits beside itself and refreshes `evals/2026-12-31-exp381-dqi-inplace-prefix3-code.json`.

| Circuit | Q | Static paid Toffolis | Scratch clean | Phase flips |
| --- | ---: | ---: | --- | ---: |
| Encode | 74 | 237 | yes | 0 |
| Encode then decode | 74 | 474 | yes | 0 |

The native simulator matched the classical encoding for all 64 GF(2^12) cases and restored every input word after roundtrip. GF(4) cases validate the classical code and BM state decoder; the KMB circuit uses GF(2^12) arithmetic.

## Boundary

This is an exact reversible code for three symbols with one raw-symbol residual. It does not show that a compact four-symbol code exists or that this prefix code alone is sufficient for future BM transitions.
