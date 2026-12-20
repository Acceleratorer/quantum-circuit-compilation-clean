# DQI breakthrough screens, 2026-12-20

The live Top 1 is 36.97325. Holding the submitted InvSqrt and chemistry
components fixed, a DQI-only route must reduce the DQI cost from about
304.974B to at most 229.772B (24.66%). These are arithmetic targets, not
verified candidate scores.

## Published reversible Berlekamp-Massey circuit

The [released circuit](https://github.com/andigu/uncompute/blob/main/tasks/dqi-reed-solomon/circuits/discovered/README.md)
uses 1,837 qubits and 442,397 Toffolis, including 227,247 Toffolis in forward
and reverse BM. Its 19-qubit exception store is already part of that footprint.
At 900 qubits, a zero-failure design can use only about 238,125 Toffolis to
meet the DQI-only Top-1 target. The released non-BM stages alone cost 215,150
Toffolis. Even assuming they fit into 900 qubits, only 22,975 Toffolis would
remain for both BM passes. The direct port is therefore not a submission
candidate. See also the [paper](https://arxiv.org/html/2610.22367v1).

## Truncated decoding radius

Using the official verifier's input-weight distribution and a binomial failure
screen, a cutoff at 24 would fail about 189 of 102,400 expected shots. The
confidence penalty raises the repetition factor to roughly 1.257. To beat the
current Top 1 with the other tasks fixed, the raw DQI `Q^2 T` cost would then
need to fall to 59.9% of today's value (a 40.1% cut). At cutoff 25, the factor
is roughly 1.538 and the raw cost target is 49.0%. Prior cutoff 18 verification
improved the circuit only about 0.09%. No circuit achieving the required cut
has been built or verified, so neither cutoff is ready for a Kaggle submission.

Both screens are quantitative rejection tests, not claims that these
architectures cannot ever be improved. The remaining two daily submission
slots are reserved for a candidate that clears local verification and improves
the current archive.
