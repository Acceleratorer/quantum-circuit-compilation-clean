# Exp-269: Chemistry B126 grouped-factor warm start

The exp-268 dictionary passes its unrestricted 19.4402 mHa span screen, but
this finite grouped least-squares warm start **fails official accuracy**:

| Official metric | Result |
|---|---:|
| error_1 | 1.1185467396411668 Ha |
| error_2 | 0.19165555820422892 Ha |
| Lambda | 286.4727854607416 |
| E_gap | 8.007033503537968 Ha |
| lambda_eff | 67.25683457125548 |

Each original group's decoded X factors are independently projected onto
that group's retained unique dictionary, with45 factor columns retained.
Coefficients of duplicated dictionary rows are divided evenly between their
copies, preserving the represented X. Target groups follow exp-268's
source permutation `[0,3,4,7,8,6,2,5,1]`.

The first76 angle-word rows are unchanged. Every new two-body row comes
directly from its source row through the exp-268 mapping; U is rebuilt from
the same decoded vectors. H2_I is set to the source-permuted parent native
offset plus the new W row sum. The official native offset
`H2_I-sum_b(W)` is preserved exactly in this run. Official `load_inputs`
supplies the fixed one-body/symmetry shifts, and `evaluate_words` evaluates
the actual mapped words at brot7. No ideal-vector accuracy substitutes for
that metric.

This failure applies to one groupwise factor projection. It does not prove
that every rank45 grouped fit on this dictionary fails. The unrestricted
span floor is a necessary numerical gate, not a sufficient grouped/rank
feasibility condition. No optimizer, compiler or native circuit run follows
the failed accuracy gate.

The conditional resource model gives6,420 Toffoli and370 model qubits;
assuming35 angle-loader workspace qubits gives405 total. These counts have
no implemented loader or measured circuit cost behind them. Official metric
evaluation took41.94 seconds; total run time was44.59 seconds.

`tmp/exp269/summary.json` records full metrics, per-group projection residuals,
source NPZ hash, mapping NPZ hash and warm-start NPZ hash.
`tmp/exp269/warmstart.npz` is an uncompiled, accuracy-failing factorization,
not a submission archive.

```
$env:OPENBLAS_NUM_THREADS='2'
.venv/Scripts/python.exe tmp/github_publish/experiments/exp-269/test_warmstart.py
.venv/Scripts/python.exe -u tmp/github_publish/experiments/exp-269/warmstart.py
```

The runner requires a fresh output summary. Synthetic checks verify exact X
reconstruction when deleted coefficients are zero, correct coefficient
splitting over duplicates, source-group permutation and preservation of
native offsets. Runtime assertions bind the parent SHA, mapped addresses,
source words and factor dimensions.
