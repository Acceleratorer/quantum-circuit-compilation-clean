# Exp-253 — Live-wire affine substitution of Chemistry Toffolis

All **3,220** incumbent Chemistry CCX gates were checked at their actual circuit positions. None of their control products is in the affine span of the other live wires, excluding the target, over the combined legal forward/reverse domain. Thus this concrete substitution cannot reduce the incumbent gate count. It is not a general circuit lower bound.

For `CCX(a,b,t)`, compute the exact Boolean function `w[a] & w[b]` on all 1,219 legal addresses in both pass directions. If it equals one affine combination of other current wires, replace the gate by `X(t)` for the constant plus one `CX(source,t)` per selected wire. Excluding `t` prevents self-control or erasure. One shared relation must work in both directions. The replacement matches the original intermediate computational-basis state exactly on this reachable domain and adds no phase, so equality extends to its coherent span. Unrestricted unitary equivalence on arbitrary register states is not claimed.

This is distinct from [exp-211](../exp-211/README.md): that experiment omitted a gate, ran the unchanged nonlinear suffix, then allowed final affine repair. Here the exact intermediate state is restored before the nonlinear suffix.

The original and resulting full circuits both pass BLTC's exact forward/reverse replay, including every HMR measurement phase fix-up, unconditional phase, restored address wires and zero scratch. All phase and measurement operations remain unchanged. Since no substitution exists, the output's 15 loader binaries and NPZ are byte-identical to the source. No full native verifier or Kaggle submission was repeated for this unchanged family.

The [record](../../evals/2026-12-21-exp253/summary.json) identifies the NPZ SHA and per-slot results. Only `dfthcsos/submission.npz` and the fifteen Chemistry loaders are opened from the exp-249 archive.

The independent small test compares 100 solves with exhaustive XOR enumeration and checks target exclusion and the zero function. With a kit path, it also exercises a synthetic successful CCX-to-CX replacement, verifies both pass directions and scratch, then removes a phase fix-up to confirm replay rejects it.

```powershell
$env:OPENBLAS_NUM_THREADS='2'
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-253/test_affine.py tmp/exp210_kit/python/bltc
.\.venv\Scripts\python.exe -u tmp/github_publish/experiments/exp-253/substitute.py tmp/exp249/submission.zip tmp/exp210_kit/python/bltc tmp/competition_data_refresh/verifiers/dfthcsos fresh_output
```

Use a fresh output directory. The pass does not search nonlinear substitutions, changes to earlier gates, different table encodings, or coordinated changes across loaders. Those possibilities remain open.
