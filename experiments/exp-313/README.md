# Exp-313: Seven-coordinate Chemistry block experiment

An ignored copy of the Chemistry engine changes only `CMAX=6` to `CMAX=7`; upstream source is unchanged. Pinned identities, process exits and measurements are in [evaluation records](../../evals/2026-12-23-exp313/).

The supported old case preserves the exact price `[189, 1162]` and passes forward/reverse phase/scratch replay. The new one-block low3 search extracts a circuit with 99 products plus 148 infrastructure Toffolis: **247 Toffolis, 194 qubits**. Exact replay passes with a 256-wire analysis allowance. It exceeds the actual 128-qubit limit and costs more than the retained slot's 244 Toffolis, so it is rejected.

Six structured-span probes yield Toffoli proxies 248, 310, 306, 320, 320 and 312. None improves the parent. Both bounded worker processes exited normally with code zero; neither yielded an accepted circuit or submission. These finite searches do not establish a general lower bound.

The random-search `candidate_lines` field in the original receipt describes the last priced proposal, which can differ from the restored selected state. New script output labels it `last_priced_proposal_candidate_lines`; the raw receipt is preserved unchanged. Extracted circuit resource counts are the relevant measured result.

Run from the workspace root with the pinned compiler kit, retained table and upstream Chemistry engine available in ignored `tmp/` paths:

```powershell
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-313/merged_seven.py
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-313/structured_spans.py
```

Both commands require fresh output directories. Preserve existing receipts before rerunning. The second command consumes the first command's generated engine and receipt.
