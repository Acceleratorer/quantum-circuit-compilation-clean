# Exp-435 — Seventh symbol at the 900-qubit cap

| Output | Width | Static Toffolis per direction | Rows per direction |
| --- | ---: | ---: | ---: |
| [State six with seventh discrepancy](feedback.json) | 898 | 13,142 | 15,360 |
| [State seven](state7.json) | 900 | 15,618 | 34,816 |

Both directions matched every wire of the direct BM reference with
zero phase flips. The state-seven panels include all 16,384 embedded
GF(4) sequences, 14,336 constructed rows forcing zero and nonzero
discrepancies and 4,096 uniform rows. The first two panels each cover
20 signature transitions. Repeated rows count separately.

## Feedback calculation

Use zero-based input indices. At step i let C_i be the connection
polynomial before the update, d_i the discrepancy and f_i=d_i/last.
The correction to a formal prediction is d_i*x^i/(C_i*C_{i+1}).
For the coefficient at degree six only two short corrections are
needed after predicting from state four.

* Step four adds d4 times the square of the old C1, plus d4*f4^2
  at shift one or d4*f4 at shift two.
* Step five adds d5*f5 at shift one.

For the initial prediction, use the normalized coordinates in Exp-433.
Write b for last, c for C1 and e for C2 at state four.

| Signature | Initial prediction for S6 |
| --- | --- |
| (0,5), (4,1) | 0 |
| (1,4), (3,1) | a*u^2 |
| (2,2) | a*u^2 + b*(c^2+e)^2 |
| (2,3) | a*t*u^2 |
| (3,2) | a*u^4 |

The circuit collects these terms while the original registers are live.
The oracle computes the feedback directly from C after six symbols
and the six raw inputs, independently of the formulas above.

## State update

C6 is zero or a copy of last, so clearing the copy makes C6 and the
future B3 available as two temporary field words. On growth three
old signatures can reach (4,1). A nonzero C2+B2 identifies old (3,2).
Otherwise a nonzero C3+B3 identifies old (3,3). The other path is
(3,4). At (5,1) test C4 to distinguish old (2,4) from (2,5).
These tests erase the temporary branch bits before restoring C6.

C1–C7 replace the first seven words. B3 occupies q882–893 and the
high shift bit reuses q899. Wires q894–898 return to zero. The other
63 input words are preserved.

## Scaling decision

The [classical series screen](series.json) matches the direct BM
discrepancies on all 21 sequences of length 70. Directly expanding
both reciprocal series for each correction uses 38,494 nonzero field
products on the 35-point power sum. At 42 paid gates per product this
would cost 1,616,748 gates before reversible cleanup. This is a pricing
model for that implementation, not a lower bound or a KMB measurement.

With the plan's conditional 216,804 gate target, traversing state seven
twice leaves at most 1,473 gates on average per remaining symbol per
direction even before other DQI operations. Symbol seven alone added
3,486. Seek a shared or blocked recurrence before extending this direct
schedule. No full DQI verifier or score is claimed.

## Reproduce

From the Git root with the project Python environment active

~~~powershell
python experiments/exp-435-seventh-feedback/seventh.py
python experiments/exp-435-seventh-feedback/state7.py
python experiments/exp-435-seventh-feedback/series.py
~~~

These regenerate local KMB files and tracked JSON receipts.
