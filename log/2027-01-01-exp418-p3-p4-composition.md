# 2027-01-01 — Exp-418 composed p3/p4 selective decoder

Exp-418 sequences the Exp-415 p3 and p4 selective KMBs, then removes a
marker recreated by the p4 adapter on consumed p3 outputs. The reversible
cleanup predicate matches exactly the six p3/p4 target rows and singles out
p4 with word[3] = 0; the net toggle clears the marker only on p3.

Independent rerun passed on all 768 checked BM states:

| Check | Result |
| --- | ---: |
| p3 targets decoded | 4/4 |
| p4 targets decoded | 2/2 |
| Off-branch exact identity | 762/762 |
| Target added wires clean | yes |
| Total phase flips | 0 |
| Peak qubits | 78 |
| Static paid Toffolis | 12,552 |

The cleanup predicate costs 12,287 of the total static paid Toffolis.
This composes only the p3/p4 branch tails; p0/p1/p2, L2, S3, and a complete
BM decoder remain open. Verification is limited to the 768-state basis
corpus and does not establish arbitrary 78-bit or superposition behavior.

Reproduce from the repository root:

    & '..\..\.venv\Scripts\python.exe' 'experiments\exp-418-p3-p4-composed-selective-decoder\compose_selective.py'

Evidence: [report](../experiments/exp-418-p3-p4-composed-selective-decoder/README.md)
and [receipt](../experiments/exp-418-p3-p4-composed-selective-decoder/result.json).