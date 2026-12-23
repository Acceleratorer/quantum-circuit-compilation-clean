---
id: exp-f216
title: Selective r51 junction transplant audit against retained M15 DQI
status: rejected_static_audit
task: dqi
date: 2026-12-23
---

## Hypothesis
The newly discovered qv2-dqi-r51p source may contain a junction, jet, or hoist transformation that can be transplanted into the retained M15 DQI without inheriting r51p's higher failure rate and width.

## Preregistered gate
A candidate must be source-owned, verifier-ready, fit the official register contract, and beat the retained M15 cost of `304626614249.2581` after a full 102,400-shot official verification. No unverified static estimate can replace that gate.

## Audit
Compared the r51p derivation, generator, and complete `src/` lineage with the checked-in qv2_m4 provenance and the retained M15 artifact metadata. r51p is a separate complete generator family. Its junction and hoist changes alter the chain representation, ledger, terminal handling, and classical bit canonicalization together. The repository does not contain an M15 source-level intermediate representation or a verified patch boundary where one of these components can be transplanted safely.

The r51p receipt is independently useful as a bound. It uses Q901, 342,626 static Toffoli-like gates, mean 342,421.41594726563, and official cost 332,665,085,984.2998 with one value error. This is `1.0920x` the retained M15 cost. The static reduction versus its r50 parent does not overcome the measured mean and width terms.

## Decision
Rejected before build. Copying r51p source into the M15 kit would be a new unverified circuit family, while selective edits cannot be justified from the available source boundary. Preserve r51p as a documented research lineage and keep M15 as the incumbent.

## Next search direction
Search for a source family with both a lower measured mean than M15 and an explicit byte-level generator, or derive a new junction design with a measured target below approximately 233.358 billion. Any future candidate must be preregistered before a Kaggle build.

No Kaggle submission was made.
