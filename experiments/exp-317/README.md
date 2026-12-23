# Exp-317: New public numerical InvSqrt output screen

Three public notebook output inventories are read through the official Kaggle SDK, including all file-list pages. Only exact `invsqrt.kmb` and `submission.zip` output basenames are downloaded into ignored staging folders. Only the exact `invsqrt.kmb` member is opened inside a ZIP. Notebook code, logs and other problem-family members are not read. Output hashes identify the observed artifacts; no immutable notebook version number is claimed.

| Public source | Numerical InvSqrt result |
|---|---|
| [Alex Chilton](https://www.kaggle.com/code/alexchilton/33-89-lb-which-circuits-survive-private-salt) | Exactly the current `469dd662...` hash; native checks reused by byte identity |
| [KozyKappa phase refinement](https://www.kaggle.com/code/kozykappa/vqcc-33-87811-lb-adaptive-phase-refinement) | New `b91bdc13...` hash, 36 qubits, 1,560 static Toffoli-like gates |
| [Areeb](https://www.kaggle.com/code/areebbb/qai-hidden-costs-of-quantum-circuits-33-88501) | Both the direct numerical output and ZIP numerical member exactly match current; the ZIP itself also matches downloaded account submission 60321813 |

Alex was initially observed RUNNING and was not downloaded in that attempt. On the next observation it was COMPLETE. The initial observation remains separate; no notebook was launched or restarted by this workflow. The completed inventory has four selected artifacts and two unique numerical hashes across the three sources.

Only the new KozyKappa numerical hash is simulated again. The unchanged, SHA-pinned official verifier checks x=1..19,600 with 64 shots/x: **PASS, 1,254,400 shots, cost 58,903.93029604872**. The existing current hash has matching-scope cost **58,867.29060296836**, so the new source offers no lower limited component cost. This is not a whole-domain comparison or an aggregate Kaggle-score claim. The current hash's existing all-input one-shot receipt is explicitly identified when duplicate evidence is reused.

Existing cancellation/pair-merge templates are also applied to the new KozyKappa hash. Both variants retain 36 qubits and 1,560 static Toffoli-like gates; only Clifford gates cancel. Neither variant demonstrates a scoring-resource gain, and neither is adopted or claimed natively verified. No new submission is made. This is a three-source screen, not an exhaustive public frontier search.

Small receipts and hashes are archived in [the evaluation folder](../../evals/2026-12-23-exp317/). The interoperability test builds a small numerical ZIP with a deliberately invalid unrelated payload and confirms that only the numerical member is parsed, plus absent-member and filename-selection behavior.

```powershell
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-317/test_selection.py
.\.venv\Scripts\python.exe -u tmp/github_publish/experiments/exp-317/public_outputs.py --output tmp/exp317_refresh
.\.venv\Scripts\python.exe -u tmp/github_publish/experiments/exp-317/screen.py
```

Run from the workspace root. Staging/output directories must be fresh; preserve existing receipts before reproduction. `screen.py` consumes the named refresh directory and pins the newly reviewed numerical hash. A changed public artifact requires identity review before screening.
