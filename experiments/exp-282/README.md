# Exp-282: Exact integer-grid Chemistry angle-coordinate descent

A bounded quantization-aware prototype reduces the two-body error from
**326.220116936 mHa to303.496565160 mHa** while keeping W fixed. All30
accepted moves change one seven-bit angle word by+1 or-1 modulo128. The
run stops at its30-step limit after26.86 seconds of optimization, below the
90-second cap. Total time, including reference setup and final independent
checks, is57.07 seconds. The20 mHa gate is still not met.

Unlike continuous-vector fitting followed by rounding, every accepted state
is already on the exact angle grid. The method does not use a straight-through
estimator or change continuous vectors independently of their encoded words.
It is a bounded sampled coordinate search, not a convergence or optimality
claim. No one-body error, normalization, lambda_eff or score is evaluated.

The initial body-only22x63x19 representation is
`tmp/exp245/quantized.npz`, pinned to SHA-256
`84721bcf4ad2a74d4faa78730dbfcc2f4209147686a506a349cb717ff1928e8a`.
The current baseline NPZ is pinned to
`06e259ba9cfda30b26905149977e8ab8e0bf294247a00de488081d7c73e69e30`.
Its official `load_inputs` supplies the fixed symmetry shift and verified
reference integrals, and its tree supplies the angle decoder edges. Initial
direct error0.3262201169357934 Ha reproduces exp-245's quantization audit.

Each round samples512 distinct body-row/angle-column coordinates with seed282
and officially decodes both neighboring integer words. The first-order
residual term ranks these1,024 proposals. At most128 are then scored with
the exact finite-step formula derived in [formula.md](formula.md), using a
batched residual-times-delta multiplication. The best strictly negative
scored move is accepted. The gradient ranking is approximate; the accepted
finite-step error change is exact algebra evaluated numerically. No loader
compiler or higher compiler seed search is involved.

The residual and X factors receive rank-two/rank-one updates after each
accepted move. At the end, every body row is decoded again independently,
all grouped X factors and the dense tensor residual are rebuilt, and their
direct norm is checked against the accumulated changes. Final direct error
is0.3034965651599124 Ha, versus predicted0.30349656515991186 Ha. Maximum
entrywise residual disagreement is6.51e-16.

`tmp/exp282/summary.json` records all30 word moves and their exact squared-error
changes, proposal counts, timings and hashes of both inputs, the official
decoder source, tree, fixed target tensor and output body NPZ.
`tmp/exp282/best_body.npz` contains the new integer words, unchanged W, decoded
U and tree edges. It is a body-only research artifact, not a submission.
Since error2 remains above20 mHa, no full metric, compiler or native circuit
run follows.

```
$env:OPENBLAS_NUM_THREADS='2'
.venv/Scripts/python.exe tmp/github_publish/experiments/exp-282/test_grid.py
.venv/Scripts/python.exe -u tmp/github_publish/experiments/exp-282/grid.py
```

The runner requires a fresh output summary. Tests first verify60 independent
dense update identities and20 official single-angle decodes against direct
small grouped-tensor reconstruction. The full prototype then verifies its
initial audit value and independent final reconstruction. No additional
dependencies, GPU computation or global settings are introduced.
