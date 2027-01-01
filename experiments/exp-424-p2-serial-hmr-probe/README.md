# Exp-424: p2 serial-HMR probe

## Scope

This experiment screens the 648 checked p2 pivot-code mappings and verifies a
one-wire-at-a-time controlled-HMR primitive under both selector values. It
does not build the reversible BM-state-to-pivot stage or an end-to-end p2
decoder.

## Findings

- The p2 formula has 648 distinct codes and 648 distinct target prefixes. The
  classical Exp-406 pivot decoder maps all 648 codes back to the checked
  prefixes.
- Only 48 mappings are identity; 600 need a nontrivial transform. A single
  affine map over GF(2) does not fit the table: 558 rows contradict the affine
  fit. Greedy per-case source and destination signatures use 6–10 bits.
- Reusing one globally clean HMR wire sequentially passes the Exp-411
  selector-controlled inverse-stream round trip on all 4,096 12-bit values
  for both selector values. Peak borrowed pool use is 23, plus the dedicated
  HMR wire, within a 27-wire workspace. Off-branch identity, on-branch
  round-trip, scratch cleanliness, and phase checks all pass.

The serial HMR result addresses a workspace primitive measured against
[Exp-417](../exp-417-p2-wrapper-workspace-audit/README.md), but it does not
implement the p2 state-to-code arithmetic. The remaining p2 map needs a
selector-controlled variable-denominator division by
`q = C2 + (C1 + B1) * B1` and a reversible cleanup schedule.

## Resources and limits

The HMR harness uses Q=40 and 3,334 static paid Toffolis. Its dynamic sample
count is 25,396,889 paid Toffolis over 8,192 shots. These are wrapper-probe
costs, not an estimate for a complete p2 stage. Verification covers
computational-basis inputs; selector-superposition behavior was not simulated.

## Reproduce

From the repository root:

```powershell
& '..\..\.venv\Scripts\python.exe' experiments\exp-424-p2-serial-hmr-probe\p2_selective_probe.py
```

The command rewrites `result.json` and the ignored local
`serial_hmr_roundtrip.kmb`. The receipt records the KMB SHA-256.
