# Exp-418: composed selective p3/p4 decoder

This experiment sequences the two branch-selective KMB artifacts from
Exp-415, then clears a marker that the p4 stage recreates on p3 outputs.
On the checked corpus, added[24:25] = 00 matches exactly the six p3/p4
target rows; adding word[3] = 0 narrows that selector to the two p4 rows.
The XOR of those predicates clears added[26] only on p3.

## Reproduce

From the repository root:

    & '..\..\.venv\Scripts\python.exe' 'experiments\exp-418-p3-p4-composed-selective-decoder\compose_selective.py'

The script writes result.json and p3_p4_composed_selective_decoder.kmb.

## Result

The combined stage decodes all 6 selected target states and preserves the
other 762 checked BM states exactly. Target added wires are clean and there
are zero phase flips. Resources are Q78 and 12,552 static paid Toffolis,
including 12,287 for the marker-cleanup predicate.

| Branch | Targets decoded | Other selected targets | Target scratch clean | Phase flips |
| --- | ---: | ---: | ---: | ---: |
| p3 (L=4, shift=1) | 4/4 | 2 | yes | 0 |
| p4 (L=0, shift=5) | 2/2 | 4 | yes | 0 |

## Limits

This composes only p3 and p4 branch tails. p0, p1, p2, S3, and the complete
BM decoder remain open. Verification covers the 768-state basis corpus;
arbitrary 78-bit inputs and selector superpositions were not tested.