# Exp-419: c821 InvSqrt candidate

## Scope

Rebuild and evaluate the public c821176a InvSqrt circuit against the current
V43 portfolio component. No Kaggle submission was made.

## Provenance

- Atakan Aldemir, [QCC: Measure Early, Fix the Phase Later](https://www.kaggle.com/code/atakanaldemir/qcc-measure-early-fix-the-phase-later), Apache-2.0 notebook source.
- Alex Chilton, [34.03 LB | Which Circuits Survive Private Salt?](https://www.kaggle.com/code/alexchilton/34-03-lb-which-circuits-survive-private-salt), which names c821176a as its newest InvSqrt pick.
- Kaggle CLI reports the Atakan notebook last run at 2026-12-31 19:22:41 UTC. At the time of this check its kernel status was RUNNING; the output ZIP had not yet appeared. The source manifest itself pins the candidate SHA-256.

The notebook transforms its carry-path V4 parent (invsqrt SHA-256
2815380b54e80166ebe70a2674de46e172624c58b1da6eab5eea4da8339be846) through
intermediate 9b6fc658 and 1cfa2a72 circuits, then applies its V5 conditional
adder routing. Independent execution of those public notebook cells recreated
the exact c821176a KMB byte-for-byte. The intermediate 1cfa2a72 hash also
matched the source.

## Candidate

- File: invsqrt.kmb
- SHA-256: c821176aab85ad06070ca202c02bc91e0e0747f5c20cdcd89730e6c2b361481e
- Size: 301,975 bytes
- Qubits: 36
- Instructions: 33,618
- Toffoli-like instructions: 1,543

The rebuild script writes the KMB into this directory; `result.json` records
the generated file's SHA-256.

Alex Chilton's notebook reports default-salt cost 58,449.10580 for c821176a,
versus 58,449.13259 for the V43 component 7a57c23a. The component reduction
is 0.02679. This is a very small improvement and is not a Kaggle score claim.

## Reproduce

The source notebook and Carry Paths V4 parent were pulled with Kaggle CLI.
The rebuild script executes only the pinned circuit-generation cells and
checks each intermediate against its expected hash.

    & '..\..\.venv\Scripts\python.exe' -m kaggle kernels pull atakanaldemir/qcc-measure-early-fix-the-phase-later --path 'tmp\public-refresh-20270101-0200Z\atakan-source' --metadata

    & '..\..\.venv\Scripts\python.exe' -m kaggle kernels output atakanaldemir/qcc-carry-paths-and-phase-budgets --path 'tmp\public-refresh-20270101-0200Z\carry-v4-output' --file-pattern 'submission\.zip|carry_audit\.json'

    & '..\..\.venv\Scripts\python.exe' 'experiments\exp-419-invsqrt-c821\rebuild_candidate.py' --notebook 'tmp\public-refresh-20270101-0200Z\atakan-source\qcc-measure-early-fix-the-phase-later.ipynb' --carry-output 'tmp\public-refresh-20270101-0200Z\carry-v4-output' --competition-root '..\competition_data_refresh'
## Verification

The 1-shot full-domain verifier attempt was rejected before circuit evaluation:
the official verifier requires total shots to be a multiple of batch_size=256.
The standard 64-shots-per-x full-domain run produced no output or result and was
stopped after 30 minutes. An alternate-salt screen passed for x=0..99,999 with
64 shots per x (6,400,000 shots total), using
`exp419-alternate-salt-screen`. It reported score 58,449.028458617584 and worst
error/tolerance 0.9987437422238269 at x=957. This covers 100,000 of 3,133,452
domain inputs (3.19%); it does not establish full-domain or multi-salt behavior.

## Limits

## Later public verifier evidence

Kydyrbek Kozykorpesh's later [precision notebook](https://www.kaggle.com/code/kozykappa/34-03373-adding-more-precision), run at 2027-01-01 03:25:32 UTC, reports two full-domain official InvSqrt verifier passes for the same c821 hash. Each report covers 200,540,928 shots; scores are 58,449.105803418315 and 58,449.088449529336. The worst error/tolerance ratio is 0.9987437422238269 in both reports. The downloaded audit JSON is [stored here](upstream-precision-audit.json) with SHA-256 `0093a709ec881037970746c61ee060a9133986267aa6c26d1cf1fe5f371354a9`.

That notebook keeps DQI hash `0ace79af` and reports costs of 304.319B and 304.320B on its two panels. Its chemistry refit saves about 0.0072 cost units; its two local portfolio estimates are 34.0336458 and 34.0336123, both below our 34.03373 best. They are not Kaggle scores. Our own full-domain run still timed out locally, so the two-panel result is upstream evidence rather than an independent full replay. No submission is recommended from this marginal portfolio result.
