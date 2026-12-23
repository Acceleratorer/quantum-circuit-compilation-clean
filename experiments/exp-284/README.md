# Exp-284: Second exact integer-grid phase with exp-283 weights fixed

The bounded grid phase reduces direct two-body error from
**195.884422817 to183.344223119 mHa** with W fixed. All150 accepted moves
change one angle word by+1 or-1 modulo128. The run stops at its150-move
limit while still improving; it is not converged and remains above20 mHa.

The input is the completed exp-283 body checkpoint, SHA-256
`60e7f97c365b2ce7ad636586282a73d1b15aefbc911f98a77a1cff04edf99749`.
Its direct initial error0.19588442281727747 Ha is independently reproduced
before searching. The current exp-282 exact-step helper is reused unchanged
and its file hash is recorded. No W optimization runs in this experiment.

Five chunks of at most30 accepted moves use independent deterministic seeds:

| Chunk | Seed | Cumulative moves | Direct error, mHa |
|---|---:|---:|---:|
|1|284|30|192.367805134|
|2|285|60|189.222862093|
|3|286|90|186.895355724|
|4|287|120|185.162972696|
|5|288|150|183.344223119|

Each round samples512 coordinates, ranks1,024 officially decoded neighboring
grid proposals by their first-order residual term, and exactly scores up to128
using exp-282's finite-step formula. Only the best negative scored move is
accepted. This is sampled coordinate descent, not a global neighborhood
search. No no-improvement sample was encountered, so neither of the two
allowed extra independent seed batches was used.

After every chunk, the helper independently decodes all body rows and rebuilds
the grouped factors and dense tensor residual. The wrapper also checks source
immutability, exact W equality, integer word range and consistency of saved U
with the official decoder before saving a separate chunk checkpoint. The
maximum per-chunk entrywise residual-update disagreement is9.66e-16. A final
independent decode and dense norm confirms0.18334422311893284 Ha.

The whole grid phase, including chunk setup, direct checks and checkpoints,
took147.62 seconds, below its180-second cap. Coordinate loops themselves took
139.99 seconds. Initial target setup took29.29 seconds; total run time was
177.37 seconds. The fixed target tensor hash matches exp-282/283 exactly:
`ebf93a164b67d5e2aed426c0302c9cedb0a7ccb785c394e71d2cf0653ab9814e`.
The official fixed symmetry shift and reference come from the pinned current
Chemistry baseline. No other problem family is opened.

`tmp/exp284/summary.json` records every accepted move, chunk seed, direct check,
checkpoint hash and timing. `chunk_01.npz` through `chunk_05.npz` preserve the
completed chunks. `best_body.npz` is the last monotonic checkpoint, SHA-256
`0fe26d7b732efec46a07c5456931e7495833852886d3208ed4a9142a77d77d5e`.
It contains the new integer words and decoded U with unchanged W/tree. It is
a body-only research artifact, not a submission.

```
$env:OPENBLAS_NUM_THREADS='2'
.venv/Scripts/python.exe tmp/github_publish/experiments/exp-284/test_chunks.py
.venv/Scripts/python.exe -u tmp/github_publish/experiments/exp-284/chunks.py
```

The runner requires a fresh summary. A small nonzero-residual fixture tests
independent-seed chunk restarts, exact direct norms, one-word moves and
immutable input words/W. Actual execution validates every chunk and the
final point. No further weight fit, one-body accuracy, normalization, lambda,
score, full metric, loader compilation or native circuit run is performed.
