# Exp-247 — Exact sign-equivalent Chemistry angle encodings

Unlike the continuous fitting experiments, this experiment leaves all weight/offset coefficients and physical projectors unchanged. Each real prepared vector is only allowed to acquire an overall sign. This preserves its dyad and the exact one-/two-body reconstruction. The first angle's high bit can therefore be changed independently; it is set in 624 of the retained archive's 1,219 rows.

```text
python test_gauge.py
python screen.py submission.zip verifiers/dfthcsos encodings
python compile.py submission.zip verifiers/dfthcsos KIT encodings/first_msb_zero.npz compiled_first
python compile.py submission.zip verifiers/dfthcsos KIT encodings/prefix_5.npz compiled_five
python compile.py submission.zip verifiers/dfthcsos KIT encodings/prefix_75.npz compiled_all
python terminal_probe.py submission.zip
```

Use exp-240, two OpenBLAS threads and BLTC's `python/bltc` directory as KIT. The compiler is the unmodified Apache-2.0 ThemBones source checked by BLTC, SHA-256 `b183352b347455bd121c2e3cd5587f72b82ebfb1c94b0ccce494c5c16465f04f`, credited to team ThemBones and its public milestone-generators v2 dataset. Seed zero, effort one and four low address bits are used.

`gauge.py` walks rotations backward with one sign flag per coordinate. For edge `(a,b)`, negate its angle when the flags differ; optionally toggle the angle's high bit to fold it into `[0,pi)`, toggling both coordinate flags. These operations conjugate the real rotation by diagonal sign matrices. The final reverse sign matrix acts on the initial `e_0` only as a global sign, which is returned for verification. All transformations use integer words modulo 128. A constant high bit does not change the fractional angle unit: these remain seven-bit words with denominator 64, not a valid six-bit encoding.

The independent forward-rotation test passes 48 cases across three word widths and shuffled tree edges. The full [screen](../../evals/2026-12-20-exp247/screen.json) tests 90 unique encodings: a first-angle fold, prefixes in steps of five and individual-angle folds. All official reconstructed vectors match their originals up to the predicted sign within 1e-12 (observed errors are around 1e-15). No tested encoding lowers the mixed-rank sum of 385: the first-angle, five-angle and all-angle folds have sums 386, 390 and 399 respectively. These ranks are synthesis diagnostics, not gate counts or optimality bounds across encodings.

`compile.py` checks that only the declared words change. It tries every original loader on the new valid input/output states with BLTC's exact replay, including measurement-phase and scratch checks. A matching XOR delta alone is not enough to justify reuse, because a loader may use the word register as a carrier. Every loader that fails this check is rebuilt and independently replayed. Unchanged slots are retained only after replay passes.

| Encoding | Recompiled slots | Toffolis per pass |
|---|---:|---:|
| Retained archive | — | 3,220 |
| [First angle high bit zero](../../evals/2026-12-20-exp247/first_msb_zero.json) | 2 | 3,277 |
| [First five angles folded](../../evals/2026-12-20-exp247/prefix_5.json) | 2 | 3,306 |
| [All 75 angles folded](../../evals/2026-12-20-exp247/prefix_75.json) | 15 | 3,740 |

All three complete families pass exact replay in both directions. None improves the loader count, so no archive is submitted and a full native resource/accuracy run is not repeated. This excludes these particular compiled families, without excluding other sign choices, compilers or circuit transformations. Large NPZ/KMB artifacts remain outside Git.

A separate [terminal-mask probe](../../evals/2026-12-20-exp247/terminal_probe.json) finds no CCX in either original slot zero or one whose conservative data effect is solely the first word's sign-free high bit (wire 17). That simple paired-deletion pattern is therefore unavailable. The probe ignores phases and is intentionally conservative about nonlinear uses; it does not establish general circuit irreducibility.
