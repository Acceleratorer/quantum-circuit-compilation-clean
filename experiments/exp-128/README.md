---
id: exp-128
title: Public kernel scan after the 35.08412 refresh
task: portfolio
date: 2026-12-02
status: closed_no_go_public_artifacts
result: no_public_candidate_beats_33.40543
---

# exp-128 — Public kernel scan after the 35.08412 refresh

This scan checked newly run Kaggle kernels for a source-owned or materially
better portfolio. It found no Top-1 candidate.

## Evidence

- Live rank 1 at scan time: `35.08412` (Entangled Team).
- `alexchilton/33-41-lb-which-circuits-survive-private-salt`: local output
  reports geometric mean `33.4054`; its selected circuits are public hashes,
  and the run explicitly says no new DQI scan or production gate reduction.
- `junmiaotiao/qcc-portfolio-assembly`: receipt score `33.3087579121`; its
  summary names `3fb3bafb...` DQI and `4c903fac...` inverse components.
- `kozykappa/vqcc-33-40-verifier-guided-cheapest-set-lean`: official archive
  verification PASS at `33.3544716094`; archive SHA
  `450b08e39978378cdd4cdbf79c21e624f6e8c0556ef0b0632f00c22d0ac4dd88`, with
  public member hashes and no source-owned circuit.
- `mizeroluckygall/quantum-circuits-33-405-chem-loaders-t-repair`: receipt GM
  `33.3544716068`; members match the known public `4c903fac...`,
  `3fb3bafb...`, and chemistry loader family.
- `darkgobelin/qc-36q-invsqrt`: inverse PASS around `60,159.263`; its DQI
  and chemistry picks are the known public `3fb3bafb...` and `08ff548f...`
  components. The verified portfolio estimate is `33.3983859818`, below our
  `33.40543` frontier.
- Three source/archive kernels launched in exp-128 were also checked:
  Ahmed `24.9416`, Dmitrii `25.009`, and Rishabh’s pinned public battery had
  no source-owned improvement.

## Decision

Close without submission. Do not copy downloaded binaries into the source
  tree. Continue only with a new source-owned DQI, inverse, or chemistry design
  that clears the score gate before consuming Kaggle quota.

## Provenance

All downloads remain in ignored local staging under `kaggle/staging/scan-*` and
`kaggle/staging/exp128-*`; no generated binary is committed.

