# Exp-443 · Connected Jacobi fraction encoder

This experiment takes 70 raw moments and two zero scratch words. It handles consecutive unit increases in BM complexity at indices 0, 2, 4, … followed by optional early termination. It also preserves the all-zero input. On this domain one circuit handles 183 of the 224 Exp-436 sequences. The same 864 wires carry the data across every stage. No intermediate coefficient, shift or branch label is supplied by the host.

## Representation

At each offset write the residual series as S with a=S[0]. Normalize by a, then invert the unit series in place with the Frobenius products from Exp-442. This gives

    S = a / (1 + alpha x + x² T).

Leave a and alpha in their original slots and recurse on T. If S is identically zero, zero-preserving inversion and the zero tail leave these words unchanged. A zero constant with a nonzero tail is outside the circuit domain.

Fold from the last pair toward the first. If C and D are the current denominator and normalized numerator, the preceding denominator is (1+alpha x)C + beta x² D, where beta is the next residual pivot. The preceding normalized numerator is C. Scale D in place and add alpha times C before overwriting alpha. Permute the resulting words to [S0, C1..C35, D1..D34, 0, 0]. Both polynomials have implicit constant one. The original series satisfies C S = S0 D modulo x^70.

## Verification and decision

[Native results](native.json) compare the forward output to the direct BM denominator and the independently convolved normalized numerator. Reverse simulation starts from that reference output. Both directions check every wire, scratch, phase and simulator gate count. The runner reloads each temporary KMB in sequence and records the SHA-256 of their concatenated binary digests.

| Operation | Toffoli-like gates each way |
| --- | ---: |
| Normalization | 110,460 |
| Repeated series inversion | 900,900 |
| Folding | 79,242 |
| Total | 1,090,602 |

Reject repeated whole-tail inversion for the score target. Even without series inversion, normalization plus folding would cost 379,404 round trip, above the conditional 216,804 budget. Retain the encoder as a connected reference for testing alternatives. The 183/224 count describes this fixture set only.

## Nonunit jumps

[Classical results](variable.json) cover the mixed cases using the first nonzero residual index d−1. Extract a unit polynomial A through degree d after normalization and inversion, then recurse on the remaining tail T. This represents S as a x^(d−1)/(A+x^(d+1)T). The degree jumps agree with sequential BM. The checker verifies the denominator and all coefficients of C S. If fewer than 2d symbols remain, it reports an over-half case and checks that the final BM complexity indeed exceeds half the input length.

The variable recurrence handles 39 additional length-70 fixtures and flags two over-half cases. On all 65,536 length-eight GF(4) sequences it recovers 52,429 within the degree bound and identifies 13,107 outside it. This extension has no native circuit yet.

## Reproduce

Run from the Git root with the project Python environment. The native check uses about 340 MB of temporary KMB storage.

~~~powershell
python -B experiments/exp-443-jacobi/jacobi.py
python -B experiments/exp-443-jacobi/native.py
python -B experiments/exp-443-jacobi/variable.py
~~~
