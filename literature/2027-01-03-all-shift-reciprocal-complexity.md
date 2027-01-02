# All-shift reciprocal complexity screen — 2027-01-03

## Question

Can a fast formal-series inverse replace the direct shifted-reciprocal updates
from [Exp-455](../experiments/exp-455-sliding-reciprocal-update-screen/README.md)
inside the current DQI reserve?

## Known workload and budget

Exp-455 updates the normalized reciprocal for `m = 2..34`. The direct unit-series
division recurrence costs 7,139 GF(2^12) products, or 299,838T at 42T per field
product. Exp-449 leaves 82,056.065T for **all** remaining DQI integration work
after the paired-window subtotal and margin. That reserve is only 1,953.716
42T field-product equivalents.

## What the fast-inversion literature gives

- Kung derives reciprocal-series algorithms from Newton iteration. For one
  reciprocal through coefficient `n`, the 1974 paper gives a nonscalar upper
  bound `4n - log2(n)` and a lower bound `n+1`; the later Kalorkoti result is
  summarized as `<3.75n` nonscalar operations by Schönhage. These are algebraic
  straight-line operation counts for **one** series inverse, not Toffoli counts
  for a reversible all-shift circuit. [Kung (1974)](https://www.eecs.harvard.edu/~htk/publication/1974-numerische-mathematik-kung.pdf)
  · [Kalorkoti (1993)](https://doi.org/10.1137/0222037) ·
  [Schönhage, “Variations on Computing Reciprocals of Power Series”](https://algo.inria.fr/seminars/sem00-01/schoenhage.html)
- Newton inversion doubles the number of correct coefficients at each step and
  costs `O(M(n))` classical ring operations for one series, where `M(n)` is the
  polynomial-multiplication cost. Relaxed/online multiplication supports
  coefficient-stream algorithms, but the sources describe one series product
  or inversion, not shared inversion of every overlapping suffix in this DQI
  workload. [van der Hoeven (2002)](https://doi.org/10.1006/jsco.2002.0562)
- Those results do not specify a reversible implementation over finite
  GF(2^12), zero-pivot behavior, ancilla cleanup, or the DQI's conditional
  selector. In particular, the `<3.75n` algebraic bound is a screening proxy;
  it does not establish a finite-field Toffoli construction.

## Independent-shift budget screen

Applying the published `<3.75m` nonscalar-operation upper bound separately for
each degree index `m=2..34` gives `<3.75 × sum(m) = 2,227.5` operation
equivalents. Valuing each equivalent at the repository's 42T field-product
price gives a **93,555T upper-bound proxy**, 11,498.935T above the
82,056.065T reserve. This is not an exact cost or a lower bound: the source
counts algebraic nonscalar operations (including divisions by units), while
the 42T mapping prices a field product. It also omits field-inverse cost,
conditional pivots, coefficient routing, restoration, and cleanup. So this
calculation does **not** reject independent inversion; it only fails to certify
that it fits. An exact small-degree count and reversible schedule are needed.

## Decision and next gate

Do not start a candidate build from the independent fast-inverse estimate: its
published operation bound is already above the entire reserve and is not a
reversible cost proof. Keep the shared all-shift construction open. It must
prove the Exp-455 shift identities for every legal branch, give an exact
GF(2^12) reversible schedule with zero-pivot handling and cleanup, and cost
below the **complete** 82,056.065T reserve. No reviewed source provides that
construction or resource model. The literature lower bound for one generic
inverse is far below the target and does not rule out sharing. This is a
bounded budget screen, not a proof that either route is impossible.
