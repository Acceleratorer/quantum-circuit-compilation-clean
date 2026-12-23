# exp-f165 addendum — public receipts show all three components at a wall

While pricing levers I downloaded the public verifier receipts from
`lestep/vqcc-hybrid-v36` (14 JSON files saved to `external/`, which is
gitignored; refetch with
`kaggle kernels output lestep/vqcc-hybrid-v36 -p experiments/exp-f165/external`).
They are measurements, not circuits, and they answer a question the logbook had
open: *is any component leaving headroom on the table?*

| component | Q | T | error / limit | lambda_eff | note |
|---|---:|---:|---:|---:|---|
| invsqrt | 36 | 1433.25 | **worst_error_over_tolerance 0.99882** | — | 99.88% of the error budget spent |
| dqi | 900 | 316,113 | R pinned (see below) | — | R is a protocol floor, not a circuit floor |
| chemistry | 405 | 12,862 | **e1 0.02000, e2 0.02000** | 46.8624 | both residuals exactly at 20 mHa |
| chemistry (alexchilton) | 405 | 12,868 | e1 0.02000, e2 0.02000 | 46.8615 | independent team, identical corner |

### DQI `R` is a protocol constant, verified exactly

`R(eps+)` is computed from a **Clopper–Pearson upper bound at zero observed
errors**. With `n = 102,400` shots and the verifier's `DEFAULT_LOG2_DELTA =
-128.0`, `eps+ = -expm1(-128*ln2/102400)` and `R(eps+) = 1.1912604648` — our
reported value, to all 10 digits. `R = 1.0` only at infinite shots. So the DQI
`R` term cannot be improved by a cleaner circuit; it is set by the shot count and
confidence level, both fixed by the verifier.

### What the walls mean

Every component on the public frontier is a **constrained optimum**, not an
unfinished one:

- invsqrt sits 0.12% from its accuracy limit — the exp-010 "carries" trade
  (3 T/row for 3 fewer qubits) would blow it.
- chemistry binds both residuals and the E_gap floor at once (exp-f165 main
  text), and an unrelated team converged to the same corner, which is what a
  unique constrained optimum looks like.
- DQI's `R` is pinned by sampling; only `Q` and `T` remain, both already
  exhausted (exp-f164).

This is why the public field is clustered at 33.63202 and why the 35.69941
leader is not a slightly-better version of this archive: a local improvement of
either ~16% leg does not exist. Reaching the leader requires a *different*
factorization or a *different* circuit family, not a tune of the current one.
