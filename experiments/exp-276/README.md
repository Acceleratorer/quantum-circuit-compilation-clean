# Exp-276 — Current InvSqrt width-pressure intervals

Traced 5,116 distinct legal inputs under three specified measurement histories. Augmenting the 36 wire functions with a constant gives rank 37 during many short intervals; each such rank certifies that these same intermediate functions need 36 computational bits under an affine encoding on that history. Lower sampled ranks and discovered dependencies still need whole-domain verification.

| Fixed measurement pattern | Rank-37 intervals | Intervals with one active Toffoli | Toffolis inside rank-37 intervals |
| ---: | ---: | ---: | ---: |
| 0 | 266 | 191 | 355 |
| 1 | 281 | 203 | 373 |
| 276 | 276 | 199 | 367 |

Every observed interval starts with a CCX and ends with HMR. The first is zero-based lines 341–400, starting `CCX q23 q32 q22` and ending `HMR q22 b9`. Its pre-entry sampled dependency is simply q22=0. Across the three histories, 259/273/268 intervals respectively enter with a literal zero wire; other dependencies are affine combinations.

This motivates checking whether a compute/linear-fanout/measurement gadget can be implemented directly on 35 data coordinates with free affine conjugations. Exp-277 tests the local data-isometry condition. It must still preserve the measurement phases, validate entry relations on the full input domain and stitch all intervals into a genuinely smaller circuit. The current report does not claim a reduced-width circuit or a cost saving.

The [record](../../evals/2026-12-21-exp276/summary.json) pins the current KMX hash, stores every sampled input, rank change, interval and pre-entry dependency. Every mask is over `[constant, q0, ..., q35]`. The tests independently enumerate finite spans and verify dependency masks by direct XOR. Affine gates preserve augmented rank; only CCX, CSWAP and HMR require a new rank calculation in this circuit.

```powershell
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-276/test_pressure.py
.\.venv\Scripts\python.exe -u tmp/github_publish/experiments/exp-276/pressure.py
```

Use a fresh `tmp/exp276` output directory. These are three fixed measurement histories and sampled input restrictions, not exhaustive history coverage or a general quantum width lower bound.
