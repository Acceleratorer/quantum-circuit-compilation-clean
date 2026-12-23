# Exp-283: Weight-only refit on the new exp-282 quantized grid

Freezing exp-282's integer words and U while optimizing W reduces the direct
two-body error from **303.496565160 to195.884422817 mHa**. The run stops at
its time guard after98 L-BFGS-B iterations and104 objective evaluations.
Optimization time is87.73 seconds, within the90-second budget; total time
including setup and independent final checks is117.31 seconds.

The terminal trajectory is still improving: iteration90 has196.764415999
mHa error, versus195.884422817 mHa at the saved terminal point. This is an
open, unconverged fit, not an optimum or an infeasibility result. The20 mHa
gate remains unmet, so no full metrics, one-body reconstruction, normalization,
lambda, score, loader compilation or native circuit run follows.

This is one alternating-method phase: exp-282 first changed30 integer angle
words directly; this experiment then refits continuous weights on that
**new fixed grid**, without another grid move or float-vector rounding.
Exp-237's earlier rounded-table weight refit is related prior work on a
different9x127x44 representation; it is not rerun here.

The input is `tmp/exp282/best_body.npz`, SHA-256
`13e07e10a3aa6376a1352546103ee4f368734e74c70a1145dc2fc707dbaa3110`.
The parent baseline remains pinned to
`06e259ba9cfda30b26905149977e8ab8e0bf294247a00de488081d7c73e69e30`.
Official `load_inputs` supplies the same fixed symmetry shift and reference;
the symmetric-pair target hash is required to match exp-282 exactly.
Initial direct error0.3034965651599125 Ha is checked before optimization.

Only the26,334 W coordinates, shape22x63x19, enter SciPy. The fixed U prefix
is passed to exp-236's existing normalized-vector `Model`; only its scaled
W-gradient suffix is returned to L-BFGS-B. RMS weight scaling is
0.03925839282542766. Word and U arrays remain exactly equal to their source
arrays. Best checkpoints are saved only when their independently evaluated
direct error does not increase.

The final point is decoded again from all1,386 fixed word rows, and its
grouped factors and dense tensor residual are rebuilt independently of the
expanded optimizer objective. Direct error is0.19588442281727747 Ha,
versus expanded-objective prediction0.19588442281738855 Ha. The source NPZ
hash is checked again after the run.

`tmp/exp283/summary.json` records timings, checkpoints, source/model/target
hashes, fixed-array checks and the stop condition. `checkpoint.json` exposes
the latest monotonic checkpoint. `best_body.npz` contains unchanged angle
words/U/tree and the refitted W; it remains a body-only research artifact,
not a submission. Its SHA-256 is
`60e7f97c365b2ce7ad636586282a73d1b15aefbc911f98a77a1cff04edf99749`.

```
$env:OPENBLAS_NUM_THREADS='2'
.venv/Scripts/python.exe tmp/github_publish/experiments/exp-283/test_refit.py
.venv/Scripts/python.exe -u tmp/github_publish/experiments/exp-283/refit.py
```

The runner requires a fresh output summary. Sixty small-fixture finite
differences verify the RMS-scaled W-gradient slice. Tests also verify the
immutable U prefix and agreement between expanded and direct objectives.
The actual run checks initial provenance, fixed arrays, monotonic direct
checkpoints and independent final reconstruction. No additional grid search
or broader fit was launched.
