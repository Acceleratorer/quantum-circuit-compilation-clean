# exp-187 — QV2/ACC1 DQI source audit

This experiment audits the current checked-in DQI source tree for a measurable
QV2, ACC1, BM, or decoder change that could replace exp-186.

- Competition: `google-verifiable-quantum-circuit-compilation`
- Scope: source-level QV2/ACC1 and decoder screen
- Result: **closed; no-go at the score gate**
- Retained portfolio: exp-186 (`59958690`, public `33.63898`)

The audit found no complete decoder artifact with a verified DQI cost below
`ecf0e293` (`305001573287.28357`). The public ACC1 notebook reports a possible
Toffoli reduction at the cost of extra qubits, but does not include a complete
decoder that can be packaged and verified. The existing QV2 path already
contains the shared scale used by the retained decoder, so transferring the
ACC1 claim does not create a new circuit.

No submission was created from this screen. The best archive remains the
18-member exp-186 ZIP, which has already been submitted and locally verified.
