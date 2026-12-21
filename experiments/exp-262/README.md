# Exp-262 — Transported temporary-AND elision screen

Screened the current InvSqrt for a specific space/time tradeoff: replace a cached AND used only for CNOT fan-out by recomputing that AND at each fan-out, then omit its ancilla measurement and correction. Snapshot controls are transported through reversible affine gates so the screen does not require their original physical wires to remain untouched.

Among 1,315 CCX starts without an explicit `if`, across all 36 target wires, only **one structural prefilter candidate** remains under these rules, at preprocessed lines 12,830–12,874, with two fan-outs and 18 measurement-conditioned phase operations. Inherited conditions are still possible, and the scan cannot cross a guard boundary. Clean initial target and equality of the full phase correction have **not** been proved. No circuit rewrite or native PASS is claimed.

Even if that candidate passed the remaining proof gates, this simple substitution would replace one AND by two, adding one static CCX under its inherited guard. It cannot by itself remove the earlier width obstruction: rechecking the same 37 witness inputs on the Clifford-cancelled parent finds augmented rank **37 at line 335**, before the candidate. Thus changing only this later interval cannot enable a 35-wire affine encoding of the untouched prefix. An independently synthesized or more general nonlinear/scheduling change remains open.

The [structural record](../../evals/2026-12-21-exp262/summary.json) binds the exact source and preprocessed KMX hashes, includes all exclusion counts and the candidate's transported forms. The [early-pressure record](../../evals/2026-12-21-exp262/early_pressure.json) contains the exact minor. Line numbers refer to exp-254's proven Clifford-cancelled text, not the original source file.

The scanner deliberately stops at nonlinear/reset changes to transported controls, target-dependent control forms, other uses of the cached wire, guard boundaries, or shared measurement bits. Its negative results are not completeness claims about all ancilla-removal methods. Tests cover affine transport and those exclusions.

```powershell
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-262/test_scan.py
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-262/scan.py tmp/exp258/invsqrt.kmx fresh_output
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-262/verify_pressure.py tmp/exp258/invsqrt.kmx tmp/github_publish/evals/2026-12-21-exp261/witness.json fresh_output/early_pressure.json
```

Only InvSqrt is read. Source attribution remains in exp-258. No candidate is submitted.
