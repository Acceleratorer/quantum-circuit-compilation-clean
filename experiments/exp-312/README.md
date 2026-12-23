# Exp-312: Chemistry cache feasibility and function census

The retained Chemistry table and compiler are pinned by SHA-256 in the scripts and [evaluation records](../../evals/2026-12-23-exp312/). Run scripts from the workspace root; inputs and the compiler kit remain in ignored `tmp/` directories. No new circuit or submission was produced.

The stock low3 canonical cache exceeds the 128-qubit capacity. Raising the cap to 256 in the isolated analysis process gives Toffoli proxies 255, 250 and 231 for slots 0, 7 and 14, compared with retained costs 244, 239 and 199. Required simultaneous canonical supports also exceed available high slots. These particular unchanged templates offer no resource improvement.

Exact finite-table phase/scratch replay on all 1,219 addresses and both passes succeeds for retained slots 0 and 7. Each has 143 distinct high-only allocation functions; none is a canonical monomial in the original high coordinates. Every tracked lifetime has later writes and changes its function before erasure. Allocation counts therefore do not establish a canonical-cache design. The recorded period census is a property of the tested partial domain, not a general circuit lower bound.

Checks and reproduction:

```powershell
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-312/test_profiles.py
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-312/preflight.py
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-312/high_profiles.py --output tmp/exp312/high_profiles_new.json
```

`preflight.py` requires a fresh `tmp/exp312` directory. Existing receipts must be preserved before a rerun. The profile check covers all 32 functions on a small partial-bank domain, canonical inversion, and rejection of mixed-bank or pass-dependent values.
