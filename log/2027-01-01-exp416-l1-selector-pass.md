# 2027-01-01 — Exp-416 shared-base L1 S2 pass

Exp-416 composes the shared Exp-399 base, Exp-403 L0 map, and a selector-
controlled Exp-405 L1 S2 update. The selector remains live through controlled
HMR/transcript work; the schedule copies it before the final shift update,
then clears the copy from the final-prefix signature.

Independent rerun passed all 768 checked prefixes (256 each old L0, L1, L2):
zero state mismatches, zero phase flips, S3 preserved, borrowed scratch
released, and temporary high-L clean. The L0 and L2 branches remain identity.

| Resource | Measured |
| --- | ---: |
| Peak qubits | 78 |
| Static paid Toffolis | 13,375 |
| Peak borrowed wires | 31 |
| Peak HMR scratch wires | 12 |

Reproduce from the repository root:

    & '..\..\.venv\Scripts\python.exe' 'experiments\exp-416-l1-selector-schedule\l1_selector_probe.py'

This verifies only the shared-base plus L0 and L1 maps on the checked basis
corpus. It does not implement the L2 suffix or claim arbitrary 78-bit or
superposition behavior.

Evidence: [Exp-416 report](../experiments/exp-416-l1-selector-schedule/README.md)
and [receipt](../experiments/exp-416-l1-selector-schedule/result.json).