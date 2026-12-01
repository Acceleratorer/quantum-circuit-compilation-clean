# Candidate C,F repair

The remaining source law is implemented as an isolated model in
`paired_gap_repair.py`. Its active predicate is `not B and C and F and not
C2`; on that state it contributes `q0_(U-3)' * s_(U-3) + s_(U-4)`.

The model is not installed into the DQI generator. It proves the selector law
and charges a conservative controlled GF(2^12) implementation: 72 T per
payload plus a six-T flag, about 150 T per two-payload block-direction. Across
four paired blocks and both directions this is roughly 1,152 T, far below the
57,861-T gate. It earns a component probe, not a full build.
