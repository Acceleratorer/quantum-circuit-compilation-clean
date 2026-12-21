# Exp-261 — Affine encoding width witness

At KMX line 341 (zero based), after a CCX in the exp-258 InvSqrt, the constant function together with the 36 live computational-wire functions has binary rank **37**. An exact 37-input minor witnesses this. Therefore these same logical intermediate functions cannot all be affine functions of only 35 physical computational bits at that point.

This is a restriction on affine encodings of this particular intermediate state. It is **not** an information-theoretic or general quantum width lower bound: the whole computation depends on only 22 input bits. Reordering computation, recomputing values, nonlinear encodings or another algorithm remain open. The witness does not justify saying every InvSqrt circuit needs 36 qubits.

`rank_witness.py` uses exp-257's exact bitset interpreter, with an optional nonmutating observer added after active operations. It follows one valid fixed measurement history (every HMR outcome zero). A sampled-domain full-rank witness is enough: restricting functions to selected input rows cannot increase their rank. Finding rank 37 on a subset therefore proves the full domain's augmented rank is at least 37.

Discovery used 5,113 distinct legal x values, including 1..1,024 and seeded random full-range inputs. The program then retraces the prefix using only the 37 pivot inputs, reconstructs the 37-by-37 minor, checks its column rank and checks the transposed row rank. Each row integer stores constant 1 in its low bit, followed by q0 through q35. The [record](../../evals/2026-12-21-exp261/witness.json) includes every input and matrix row plus the exact parent hash. No new circuit or submission is produced.

The tests distinguish binary rank from real rank, check zero/independent inputs and confirm observer snapshots do not alter trace outputs. Existing feature/measurement tests pass with the observer omitted.

```powershell
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-261/test_rank.py
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-257/test_features.py
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-261/rank_witness.py tmp/exp258/inputs/invsqrt.kmb fresh_output
```

Only the public InvSqrt component is opened. Its source attribution is recorded in [exp-258](../exp-258/README.md).

The [resource budgets](../../evals/2026-12-21-exp261/cost_budgets.json) and [next gates](../../milestone/2026-12-21-chemistry-invsqrt-next-gates.md) separate this affine-encoding result from viable nonlinear/scheduling tradeoffs. In particular, saving one qubit could tolerate up to about 47.53 extra mean Toffoli-equivalents and still improve the parent cost; that remains an intermediate target, not Top 1 completion.
