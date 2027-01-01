# Exp-440 · Squared feedback with pivot corrections

The [224-sequence check](result.json) covers the same 7,840 pairs per direction as [Exp-439](../exp-439-pair-closure/README.md). The arithmetic subtotal falls from 111,300 to **65,280** Toffoli-like gates per direction at Q889. Each pair starts with the original bank. The host chooses polynomial slices and correction inputs. Coherent routing, state updates, restoration of the decoder and phase evaluation remain unpriced. The 130,560 round trip leaves 86,244 under the conditional 216,804 target before these costs.

## Selection

For even n, start with coefficients n and n+1 of F²S. Let b be the pivot and s the shift. Add b·a to the even lane and b·(e+x·a) to the odd lane. At s=1 also add the corrected even value squared divided by b to the odd lane. The first pair uses only a linear square.

| Case | Pairs | F | a | e | x |
| --- | ---: | --- | --- | --- | --- |
| 2L ≤ n | 7,507 | C | 0 | 0 | 0 |
| High L after first growth | 332 | C | C[s] | C[s+1] | 0 |
| Other high L with s=1 | 1 | B | B1+C1 | B2+C2 | C1 |

The balanced case follows Exp-436. For first growth the prefix of CS below L is just b at L−1. Multiplying by C contributes the two shifted terms in the table. At positive n every pair pays the 168-gate correction and 282-gate controlled division even when its correction inputs vanish.

## Longer gaps

Let m=n−s be the last growth index, J=m+1−L the prior complexity and R=B/C as a formal series. For high L write BS=D+x^m E with degree D below J and E[0]=b. Since B·D has degree below m, the tail of B²S starting at m is B·E. Likewise C·D has degree at most m. For t>0 the coefficient of C·E at t equals that of B·C·S at m+t. These vanish for 0<t<s because CS vanishes from L through n−1. The next two are d0 and d1+(B1+C1)d0 plus the shift-one square correction from Exp-439. Multiplying by R cancels the linear d0 term. Thus with F=B the two pivot multipliers are R[s] and R[s+1].

For s=2 the [optional window](stress.json) adds b·R1 times C1 and C2+C1² to the two lanes, using a=B2+C2, e=B3+C3 and x=C1. This costs another 168 gates at Q900. It passed all 2,304 exceptional pairs from the exhaustive length-eight GF(4) panel embedded in GF(4096), at n=6. It is excluded from the 224-sequence subtotal. For J>0 and s>2 at high L only the classical recurrence is implemented. The native checker raises on unsupported cases.

## Reproduce

Run from the Git root in order. Both native tests compare each direction independently to sequential BM and check workspace and phase.

~~~powershell
python -B experiments/exp-440-sparse-pairs/sparse.py
python -B experiments/exp-440-sparse-pairs/stress.py
~~~
