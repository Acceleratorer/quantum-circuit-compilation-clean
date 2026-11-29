---
id: exp-102
title: Screen Rithvik milestone DQI source generator
task: dqi
tests: private Kaggle build; official DQI verifier, 102,400 shots
status: closed_no_go_score_gate
date: 2026-11-30
result: Both published output hashes reproduced; best output is 309.449B with zero errors, 20.92% above the current rank-1 gate; no submission.
---

# exp-102 — Rithvik milestone DQI source screen

This experiment runs the Apache-2.0 DQI generator published in
`rithvikredrouthu/qcc-milestone-generators`. It builds both documented circuit
outputs from source, checks the published SHA-256 values, and runs Google's
official DQI verifier on each output. Compiled circuit files are not used as
build inputs.

Continue only if a measured verifier cost is near or below the live rank-1
tie gate. No competition submission is made by this screen.

The private kernel is staged outside Git because Kaggle owns its runtime and
generated circuit binaries.

## Result

The source rebuilt both published outputs byte for byte and both passed the
official verifier on 102,400 shots. The better output is
`dqi_175a61e31f5a.kmb`: Q=890, zero value/phase errors, mean T
`327,945.97`, and verifier score `309,448,968,240.58`. The live tie gate used
for this screen is `255,910,393,601.11`; this output is `20.92%` above it.
The alternate output has one value error and score `310,734,391,504.25`.

Close this lead as a score no-go. Do not submit either output. The full
receipt is [`evals/2026-11-30-exp102-rithvik-dqi-source.json`](../../evals/2026-11-30-exp102-rithvik-dqi-source.json).
