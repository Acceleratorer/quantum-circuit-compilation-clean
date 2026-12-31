# Exp-391 — four-symbol BM state injectivity

## Result

The complete standard BM state after four symbols is injective over any characteristic-two field under the update convention in [`bm_state_model.py`](../exp-045/bm_state_model.py). The inverse is explicit and casewise on `(L, shift)`; it recovers `S0..S3` from the active `C`, `B`, and last-discrepancy fields. The runnable screen checks it exhaustively across **69,904 prefixes** over GF(2), GF(4), GF(8), and GF(16), and on **65,545 deterministic GF(2^12)** prefixes, with zero collisions.

Let `c_j` denote the coefficient of `x^j`, `b` the last discrepancy, and `r=B1` (zero when the packed backup has no nonconstant coefficient). Addition below is field addition (XOR).

| Final `(L, shift)` | Inverse for `(S0,S1,S2,S3)` |
| --- | --- |
| `(0,5)` | `(0,0,0,0)` |
| `(4,1)` | `(0,0,0,c4)` |
| `(3,2)` | `(0,0,c3,c1*c3)` |
| `(2,3)` | `s1=b; s2=c1*b; d3=b*(c2+b); s3=d3+c1*s2+b^2; s0=0` |
| `(1,4)` | `s0=b; s1=c1*s0; s2=c1*s1; s3=c1*s2` |
| `(3,1)` | `s0=b/c3; s1=r*s0; s2=r*s1; s3=b+r*s2` |
| `(2,2)` | `alpha=c1+r; e=c2+alpha*r; s0=b/e; s1=r*s0; s2=b+r*s1; s3=alpha*b+r*s2+e*s1` |

Each branch denominator is nonzero by the condition that selected the branch. The `(L,shift)` pairs are disjoint and cover every four-symbol prefix, so the inverse proves injectivity; the larger-field screen is a deterministic implementation check, not the proof.

The seven branches have explicit GF(2^12) witnesses in `result.json`. In the `(L,shift)=(3,1)` branch, the last complexity increase occurs on `S3`; before that update `L=1`, so the old `C` copied into `B` has at most `C1`. Thus `B2=0` in this branch and `B1` is enough. The `(3,1)` witness `(1,0,0,1)` checks this case; `(1,0,1,0)` checks the separate `(2,2)` branch.

## Resource consequence

The state occupies 78 fixed-width bits while the consumed four-symbol prefix occupies 48. If the prefix is overwritten by this injective state map, the information-theoretic floor is `840 - 48 + 78 = 870` qubits for the full syndrome bank, leaving 30 qubits below the 900-qubit cap for arithmetic workspace. This establishes only a memory possibility. No reversible state encoder, circuit cost, or DQI score improvement has been built or measured.

## Reproduce

```powershell
..\..\.venv\Scripts\python.exe experiments\exp-391-bm-state-injectivity\state_injectivity.py
```

The run writes [`result.json`](result.json). It does not build a circuit or run the full verifier.
