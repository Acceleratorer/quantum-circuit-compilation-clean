---
id: exp-397
title: Audit packed-gauge inverse-scale and scale omissions
task: dqi
status: direct_local_lowering_fails_width_no_general_impossibility
date: 2026-12-31
result: The public #271 report omits ix/sx gate lowering; an optimistic T mapping leaves 5,193T, while the available local inverse helper already exceeds Q=900.
---

# Exp-397 — Audit packed-gauge `ix` / `sx`

## Public source inspected

The public head of [PR #271](https://github.com/corcondor/gvqcc/pull/271) is
commit `60827268ff1bf5c02800cbda14688342a70a62aa` on branch
`research/dqi269-packed-gauge-toeplitz-20261128`. Its relevant report is
[`research/dqi266_gap_independent_schur/PACKED_GAUGE_RESULTS.md`](https://github.com/corcondor/gvqcc/blob/60827268ff1bf5c02800cbda14688342a70a62aa/research/dqi266_gap_independent_schur/PACKED_GAUGE_RESULTS.md).
That report gives 153 `ix` and 85 `sx` operations per direction, says only the
54,390-CCX multiply-add subset was lowered, and explicitly leaves the scale
operations unresolved. It also says the complete Python source was delivered
separately as a research-conversation ZIP.

The checked-out public branch has only the word-level report, receipt, README,
and the proof files
[`GapIndependentSchur.lean`](https://github.com/corcondor/gvqcc/blob/60827268ff1bf5c02800cbda14688342a70a62aa/research/dqi_cutoff18_strict/GapIndependentSchur.lean)
and
[`SchurGauge.lean`](https://github.com/corcondor/gvqcc/blob/60827268ff1bf5c02800cbda14688342a70a62aa/research/dqi_cutoff18_strict/SchurGauge.lean).
There is no Python/KickMix code for the `ix`/`sx` schedule in that branch.

## T sensitivity

The Exp-396 planning envelope leaves **32,529.286T** after the phase estimate
and the two 54,390-CCX multiply-add passes. The public branch does not define
`ix` and `sx` at gate level, so the following are conditional models:

| Mapping assumption for each direction | Two-direction `ix`/`sx` | Phase + mul-add + `ix`/`sx` | Gate result |
| --- | ---: | ---: | --- |
| `ix` = 66T inverse; `sx` = 42T product; no cleanup/control overhead | 27,336T | 211,932.714T | 5,193.286T headroom |
| `ix` = 66T inverse + 45T erasure; `sx` = 42T product | 41,106T | 225,702.714T | 8,576.714T over |

The first row leaves only 5.2kT for all coherent selector logic, operation
controls, history dispatch, and other cleanup. The second row uses the
available clean inverse helper model and misses the gate before those costs.
These are sensitivity checks, not a cost claim for #271. The comparison also
mixes reported CCX counts with mean-T estimates, so neither row is a directly
comparable projected score.

## Q screen

The report's nominal storage is `840 + 12 + 12 + 35 = 899` qubits and excludes
coherent dispatch and scale workspace. Local Exp-392 measures the GF(2^12)
out-of-place inverse at 66T with 7 scratch qubits beyond its already allocated
input/output words. Even if its 12-bit output reuses a word already included
in the 899-bit state, the direct helper reaches **Q=906**. If the output slot
must also be allocated, it reaches **Q=918**. The local compute-and-erase
helper measures 111T and 31 additional qubits above its one live input.

That is a concrete blocker for directly reusing the local out-of-place inverse
primitive. A purpose-built in-place inverse, a different sharing schedule, or
reuse of dead registers could change the peak. No such lowering or coherent
workspace schedule appears in the public #271 branch, so this is not a proof
that every possible Q<=900 circuit is impossible.

## Decision

The published counts do not establish that the omissions fit. They fit only
under an optimistic arithmetic mapping with almost no budget left; the local
clean inverse implementation fails the qubit cap and, with cleanup, also
exceeds the T envelope. Keep #271 blocked until its source-level `ix`/`sx`
semantics and a native <=900Q lowering are available.

Reproduce the arithmetic with:

```powershell
python experiments/exp-397-dqi-packed-gauge-ix-sx-audit/resource_audit.py
```

This is a deterministic resource audit only. It does not build a full DQI,
run the official verifier, submit to Kaggle, or write to the upstream repo.
