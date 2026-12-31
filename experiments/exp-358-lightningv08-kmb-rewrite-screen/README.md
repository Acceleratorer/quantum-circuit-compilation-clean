---
id: exp-358
title: LightningV08 266-Toffoli KMB rewrite applicability screen
task: dqi
status: closed_no_go_incompatible_block_structure
date: 2026-12-31
result: The public rewrite targets a 900-qubit M15/M28/M15 KMB with 19-block regions and reset-specific identities; the pinned source generator emits a different 897-qubit 34-head layout, so the rewrite is not directly applicable.
---

# Exp-358 — LightningV08 KMB rewrite screen

## Public result

LightningV08's [public notebook](https://www.kaggle.com/code/lightningv08/33-94229-15-loaders-6-fewer-toffolis)
reports a 266 peak Toffoli-like gate reduction on a 900-qubit M15/M28/M15
decoder. The notebook attributes 252 gates to removing six 42-gate blocks in
two 19-block regions and another 14 gates to spare wires. It also shortens
3,440 multiplication copies, which reduces instruction count but is not part
of the reported Toffoli saving. The notebook reports 315,398.49 mean
Toffoli-like gates with no errors on one 102,400-shot draw; another draw had
one value error. These are public-notebook reports, not measurements of our
generator.

## Applicability to the pinned source

The tracked generator's expected DQI output hash is
`b3354f60e459dcebe67910363e96498f8bb0aa7f699bc016ef962015c3732fd6`, and its
build is Q=897. The pinned source describes a 658-Toffoli jet. Its final
decoder builds 17 two-head groups (34 heads) and a trailing group, rather than
the notebook's M15/M28/M15 sequence and 19-block rewrite regions. The public
rewrite also depends on exact KMB offsets, reset histories, and dormant wires
in that other circuit. Sharing 42-Toffoli multiplication blocks does not make
those full-circuit identities transfer.

The project pins the vendored decoder files with a manifest and records their
Apache-2.0 attribution in `src/dqi/NOTICE`. A compiled KMB byte rewrite would
not by itself be a reproducible source-generator change. The pulled LightningV08
kernel metadata lists parent kernels but has no explicit license field, so no
notebook code was copied.

## Score scale and decision

The 266 figure is a reported peak/static count, not a proven reduction in our
mean-T verifier metric. Even granting a one-for-one 266 mean-T reduction at
the current 217,126 mean-T gate, that is 0.1225% of the DQI target and about
0.0408% of total geometric-mean score. The estimate is therefore too small to
materially close the current DQI gap even if the block identities did transfer.

Close the direct port. Reopen only with a source-level proof of analogous
regions in the pinned generator and a measured mean-T reduction. No code was
copied, and no generator build, official verifier, or Kaggle submission was
run.

See the [structured receipt](../../evals/2026-12-31-exp358-lightningv08-kmb-rewrite-screen.json).
