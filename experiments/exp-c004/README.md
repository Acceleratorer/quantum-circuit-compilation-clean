---
id: exp-c004
title: Can the DQI decoder lose one 12-qubit word?
task: dqi
status: done
date: 2026-12-24
---

## Question

DQI cost is R × Q² × T. Our decoder (`f49a1192`) has Q = 900 and about 315,580 Toffolis per shot. What would a narrower decoder be worth, and is there a way to build one?

## The floor is 840 qubits

The verifier requires the 70 syndrome registers of 12 bits as quantum registers (`validate_registers` in `dqi/verify_submission_dqi.py`), so 840 qubits are fixed and only the 60 ancilla qubits can go. With T unchanged:

| Q | Ancilla | Portfolio score from 33.94667 |
|---:|---:|---:|
| 900 | 60 | 33.95 |
| 888 | 48 | 34.25 |
| 876 | 36 | 34.56 |
| 840 | 0 | 35.55 |

One word is worth about +0.31 points. Even no ancilla at all would not reach the leader (37.86), so width is a partial lever. One qubit at 900 is worth about 0.22% of cost, about 700 Toffolis per shot.

## Public narrower decoders are all more expensive

Cheapest public decoder at each width, from the `manifest.csv` of [manwithacat/vqcc-apache-public-circuits](https://www.kaggle.com/datasets/manwithacat/vqcc-apache-public-circuits) (zero-failure cost, local official verifier). T is the cost divided by R(0) × Q².

| Q | Decoder | T per shot | Cost vs ours | T needed to break even |
|---:|---|---:|---:|---:|
| 888 | `fe98677c61ef` (2026-10-31) | 423,978 | +30.8% | 324,170 |
| 889 | `3c03fa53dd86`, Matt Liston (2026-11-20) | 333,238 | +3.0% | 323,440 |
| 890 | `47480efbb7b9`, Ertugrul Ozer (2026-11-21) | 327,803 | +1.6% | 322,710 |
| 900 | `e00da566`, Vladislav Lavrentev (2026-12-23) | 315,398 | −0.1% | — |

The 900-qubit line our decoder belongs to started with Tony Li's (Entangled Team) `4b5721411adc` on 2026-11-20 at 316,131 and is published as outputs only, with no generator. Every later improvement is an edit of that binary, and those edits together removed only 733 Toffolis per shot in a month.

## Routes and their price

1. **Narrow our decoder.** No source exists, and a public attempt to drop the fifth word (900 → 888, ledger NR-0657) failed: about 61,000 Toffolis per shot touch that word, mostly in the zero-test ladder of the scan. The ledger reopens it only if the state held through the scan falls by a word.
2. **Improve the 890 line.** It needs 5,100 fewer Toffolis per shot (1.6%) to tie and about 13,000 (4%) to gain 0.3 points. It has no public generator either.
3. **Improve the 889 line.** It has a byte-exact Apache-2.0 generator ([mliston/vqcc-milestone-generators-32-30740](https://www.kaggle.com/datasets/mliston/vqcc-milestone-generators-32-30740)), but it needs 9,800 fewer Toffolis (3%) just to tie.

## Conclusion

Losing a word is worth at most about +0.3 points, and every route first has to cut 1.6% to 3% of Toffolis from a decoder the public has already optimized for weeks. No circuit was built. This is a multi-day project with a low chance of success, so it is parked unless a new idea appears for the state held through the scan.
