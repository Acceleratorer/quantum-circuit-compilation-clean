---
id: exp-f165
title: Chemistry lambda_eff lever screen — is the biggest unit-price row reachable?
task: dfthcsos
tests: [tests/test_exp165_lambda_eff.py]
direction: none
status: done
date: 2026-12-11
commit: <filled at commit>
result: Refuted at the retained point. lambda_eff is minimised there; any W-scale perturbation (0.98..1.02) raises it, and a 0.5% move blows error_1 from 3.19 to 62 mHa. The submitted refit binds E_gap, error_1 and error_2 to ~1e-9 at once. The naive Lambda->49 floor (lambda_eff 19.19) is unreachable because Lambda and E_gap cannot be set independently. Local value is zero, not +0.2305/unit; only a different global factorization could reopen it.
---

# exp-f165 — chemistry `lambda_eff` screen

## Hypothesis

exp-f164's unit-price table ranked the chemistry `lambda_eff` first among
reachable moves: **+0.2305 portfolio points per unit of `lambda_eff`**, versus
+0.3173 for an invsqrt qubit, +0.0355 for 1000 DQI T, +0.0249 for a DQI qubit.
Because `lambda_eff = sqrt(E_gap * (2*Lambda - E_gap))` and the strict floors
allow `Lambda -> 49.0` and `E_gap -> 3.914898`, pure arithmetic put the
attainable minimum at **19.192**, i.e. 40.9% of the current 46.862 — which
naively projects the portfolio to ~46.0.

The hypothesis under test: **that floor is reachable**, i.e. `Lambda` is a
lever we can pull down without paying elsewhere.

## Method

1. Read the authoritative computation in
   `data/verifiers/dfthcsos/scoreinfra/dfthc_math.py:evaluate_dfthc_vectors`.
2. Establish that `Lambda`, `E_gap` and `lambda_eff` are derived from **our own
   submitted arrays** (`w`, `W` from the factorization, plus the decoded angle
   words), not from fixed reference constants. `load_inputs` replaces only
   `H1_I`/`Hsym_lower` with the baseline shifts (`load_fixed_shifts`), so `S`
   and `beta_1` are fixed; `w` and `W` are ours.
3. Run the **full official evaluator** on the packaged sample submission,
   sweeping the one tensor that sets both `Lambda` and `E_gap` (`W`, via
   `lambda_h2` and the `-0.5*sum(W^2)` term of `E_SOS`).
4. Cross-check the retained *submitted* chemistry (exp-163, which is a
   different point from the sample) by inverting its published
   `lambda_eff`/T/Q receipt back to `Lambda`.

Nothing is built, no kernel runs, no submission is made. This is a measurement
of the scoring surface using the official code.

## Results

### The lever is coupled, and points the wrong way

`Lambda = sum|lambda_j| + lambda_h2(w, W)`, and `W` also drives
`h1_prime` (through `X`) and the `-0.5*sum(W^2)` term of `E_SOS`. The angle
words in a real submission were encoded *against a particular* `W`, so moving
`W` alone makes the encoded one-body rows inconsistent with `h1_prime` — which
is exactly what `error_1` measures. Measured with the full evaluator on the
sample (angle words held fixed):

| W scale | Lambda | E_gap | lambda_eff | error_1 (mHa) | error_2 (mHa) |
|---:|---:|---:|---:|---:|---:|
| 0.980 | 310.411 | 10.2689 | 79.1814 | 254.32 ✗ | 18.6396 |
| 0.995 | 308.154 | 4.7314 | 53.7925 | 62.48 ✗ | 18.6396 |
| **1.000** | **308.456** | **3.9655** | **49.3014** | **3.19 ✓** | **18.6396** |
| 1.005 | 310.224 | 4.6751 | 53.6547 | 62.23 ✗ | 18.6396 |
| 1.020 | 319.843 | 11.1978 | 83.8907 | 252.40 ✗ | 18.6396 |

`lambda_eff` is **V-shaped with its minimum at the retained point**. Both
directions are worse, and the `error_1` budget (20 mHa; currently 3.19) is
consumed many times over by a 0.5% move. `error_2` is flat because the two-body
block depends only on `w`, not `W`.

Note the direction: shrinking `W` cuts the `-0.5*sum(W^2)` term, so `E_SOS`
falls and `E_gap` moves *up* (3.97 → 4.73 → 10.27) — harmless against the
`3.914898` floor on its own, but `Lambda` rises too, and `lambda_eff` nearly
doubles. The blocker in this direction is `error_1` (the encoded rows no longer
match `h1_prime`). Going the other way (grow `W`) would need `E_gap` to fall,
and that is where the floor binds — which is why the retained refit sits on it.

### The submitted chemistry is a saturated corner

Inverting exp-163's official receipt (`score = lambda_eff * T * Q` with
T=12,862, Q=405, score 244,111,283.61454204) gives `lambda_eff = 46.86238`,
`Lambda = 282.435`.

| constraint | submitted value | wall | ratio |
|---|---:|---:|---:|
| `E_gap` | 3.914898000017274 | 3.914898 (floor) | **1.000000000004** |
| `error_1` | 0.01999999996000004 | 0.020 (limit) | **0.999999998000** |
| `error_2` | 0.019999999962014122 | 0.020 (limit) | **0.999999998101** |

All three bind to ~1e-9 simultaneously. The exp-163 refit is a genuine
optimiser output: it was driven until the accuracy budgets (both 20 mHa) and
the gap floor were all exactly spent, which is what a constrained minimum looks
like. `Lambda` = 282.4 is *not* near its own floor of 49.0 — that flat number
is irrelevant here, because `Lambda` cannot be lowered independently of the
other two: it is set by the same `(w, W)` that set the residuals.

There is therefore no feasible direction that lowers `lambda_eff` further:

- **`E_gap` is the lever that would work, and it is pinned.** At the submitted
  point `d(lambda_eff)/d(E_gap) = +5.94`, so *lowering* the gap does lower
  `lambda_eff` (3.9149 → 3.9000 would give 46.862 → 46.774). But `E_gap` is
  exactly `3.914898000017274` against a strict floor of `3.914898` where
  equality is rejected — there is no room to move in the one direction that
  pays.
- **`Lambda` would also work, and it is coupled.** Lowering `Lambda` by 1%
  alone would give `lambda_eff` 46.626. But `Lambda` is not free: it is set by
  the same `(w, W)` that set the residuals, both of which are already at 100%
  of their budgets. On the sample, a 0.5% `W` move re-spent the entire
  `error_1` allowance twice over.

So both levers point the right way and both are blocked — one by a hard floor
at equality, the other by a budget with nothing left in it.

**Caveat on scope.** This refutes *local* improvement of the retained point.
It does not prove no different factorization exists that scores better — a
different global optimum could. What it does establish is that the naive
"Λ → 49 gives λ_eff 19.19" reading is unreachable, because 19.19 assumes `Λ`
and `E_gap` can be set independently and they cannot.

## Conclusion

The largest row in the unit-price table is worth **nothing further** at the
retained point. The independent-lever arithmetic that produced `+0.2305/unit`
and the `19.192` floor treated `Lambda` and `E_gap` as separable; the verifier
renders them jointly determined by the same tensors, and the retained solution
already sits at the optimum of that joint surface, saturated to 1e-9.

This is the same class of error exp-f164 corrected in its own header: a lever
that is real in the cost formula but already spent in the solution.

### What this leaves

Tie price against the live leader **35.69941**: the cost product must fall
**16.39%** (factor 1.19603). No single task can supply that:

| lever | now | required alone | plausible? |
|---|---:|---:|---|
| invsqrt Q | 36 (C=1670 T) | ≤30.1 qubits, or −16.39% on cost | **no** — break-even is only **47.72 extra T per qubit**; k=3 at zero cost still gives −8.33% |
| DQI T | 316,116 | ≤264,305 (−16.39%) | no source screen within 18–20% |
| DQI Q | 900 | ≤822.9 (−77.1 qubits) | pays ~1,000–1,600 T/qubit (exp-f164) |
| chemistry `lambda_eff` | 46.862 | ≤39.18 | **refuted here** — saturated at the retained point; only a different factorization reopens it |

The invsqrt row is worth spelling out, because its arithmetic differs from
DQI's. `cost = Q * C` with `Q=36`, `C=1670.2163`, so removing one qubit is
worth at most `C/(Q-1) = 47.72` additional Toffolis — a **2.86%** allowance on
`C`. Unlike DQI (where a qubit is worth ~700 T), the invsqrt qubit is cheap to
lose because `C` is small; but it is also cheap to keep, so the same remover
must cost almost nothing. At zero added Toffoli, removing 3 qubits gives
−8.33%, still only half the 16.39% a solo tie needs.

A realistic path is a distributed cut of ~**5.79% on each of the three**
(equal thirds of the 16.39%): invsqrt 36→34 (−5.56%, essentially the whole
share), DQI T 316,116→297,805 (−5.78%), chemistry T·Q → −5.79%
(e.g. T 12,862→12,117 at fixed Q, or Q 405→381.5 at fixed T). That is three
independent ~6% gains landing at once — a harder ask than any one of them, and
outside what any source-owned screen in this logbook has demonstrated.

## Status

- 2026-12-11: computed from the official verifier code and the packaged sample
  submission; retained-chemistry figures inverted from exp-163's receipt.
  Reproduce: `tests/test_exp165_lambda_eff.py` (arithmetic only — the evaluator
  sweep is a one-off measurement recorded in the table above, not re-run by the
  test suite because it needs the evaluation stack and ~1 min per point).
- No build, no kernel, no submission. The retained archive stands.
