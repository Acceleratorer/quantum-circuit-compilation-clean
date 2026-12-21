# Exp-254 — Conservative InvSqrt gate cancellation

Removed 2,818 X and 1,628 CX gates from the retained public Atakan v29 InvSqrt circuit using self-inverse cancellation across conservatively commuting operations. Static Toffoli count remains 1,780, rotation count remains 33, and width remains 36 qubits. There is no demonstrated leaderboard-cost improvement, so this rewritten binary is not submitted or adopted as the retained best.

The pass uses exact gate identities: controlled-X gates commute when neither target occurs among the other's controls; diagonal gates commute; a controlled-X gate commutes with a diagonal gate when its target is outside the diagonal support. For SWAP/CSWAP the pass only permits commuting across disjoint support. Matching control orders are canonicalized for symmetric gates. At most 256 preceding retained operations are considered.

HMR, classical operations, explicit `if` gates, condition push/pop, metadata and unknown instructions are barriers. Gates inside an inherited condition region share the same unchanged classical guard: no rewrite crosses a guard change or measurement. Conditional versions of commuting gates with the same stable guard also commute. Cancellation therefore preserves the quantum operation for every measurement history, without relying on restricted input samples. The RNG seed derived from the modified binary hash changes, so finite-sample costs can fluctuate even when the operation and expected cost are preserved.

The independent test checks all 32 basis states, including exact rational phases, on 40 random five-qubit circuits; that covers the full operation for these monomial-unitary test circuits. It also checks barriers, target/control conflicts and diagonal interactions. This tests the implementation alongside the algebraic argument; it is not an exhaustive test over all possible circuits.

The unchanged official InvSqrt verifier separately returns [PASS](../../evals/2026-12-21-exp254/local_smoke_receipt.json) on **1,254,400 shots** (x=1..19,600, 64 shots each), with worst error/tolerance 0.9988234118645649 at x=484. This is deliberately **limited-domain validation**, not a complete competition receipt. Its displayed cost is not a full-domain cost or Kaggle score. No wall-time speedup is claimed because no controlled throughput comparison was run.

The [rewrite record](../../evals/2026-12-21-exp254/summary.json) identifies both binary hashes. The parent is SHA-256 `56938053beb580577bfbd63c43619f4cb80f5b9ed845e6838626166d17e809e5`, attributed in [exp-249](../exp-249/README.md) to Atakan Aldemir v29, Apache-2.0. Its provenance and existing upstream full receipts belong to that parent hash; they are not new full receipts for the rewrite. Binaries stay in ignored workspace storage.

```powershell
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-254/test_cancel.py
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-254/cancel.py tmp/exp249/invsqrt.kmb fresh_output
.\.venv\Scripts\python.exe -u tmp/competition_data_refresh/verifiers/invsqrt/verify_submission_invsqrt.py fresh_output/candidate.kmb --max-workers 1 --max-x 19600 --shots-per-x 64 --batch-size 256
```
