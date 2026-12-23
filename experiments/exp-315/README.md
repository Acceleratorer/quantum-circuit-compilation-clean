# Exp-315: Account-best numerical inverse square root audit

Only `invsqrt.kmb` is read from the downloaded account submission **60321813**, reported COMPLETE at **33.88501** in the saved account receipt. This is the teammate's existing result, not a new result produced by this experiment. The archive, member and unchanged official InvSqrt verifier are pinned by SHA-256 in `audit_invsqrt.py`.

The circuit uses **36 qubits and 1,559 static Toffoli-like gates**. The official limited check covers x=1..19,600 with 64 shots per x: **PASS, 1,254,400 shots, cost 58,867.29060296836**. V11's existing matching-scope receipt is 59,181.70700594633. Lower InvSqrt component cost is better; neither number alone is an aggregate Kaggle score.

The existing exact cancellation/pair-merge templates retain 36 qubits and 1,559 static Toffoli-like gates in both variants. Clifford cancellations provide no demonstrated scoring gain. A rank-37 finite minor appears at original KMX line 1,818 (zero based), constraining affine encodings of those same intermediate functions to at least 36 wires. This is not a general quantum-width lower bound.

The new circuit's Boolean phase features differ from V11 on 39,395 sampled inputs. A sampled phase LP initially suggests a useful control refit and a one-rotation deletion. Five additional global measurement assignments reproduce sampled features and phases. These are opportunity gates, not proofs over every input or measurement history.

Whole-input-domain HMR0 extraction then checks all **3,133,452 legal x**, including exact input/scratch restoration and baseline phase tolerance. The full-domain control's predicted synthesis gain is only **0.0000016973 T**, below the 0.1 T candidate threshold. The proposed deletion of rotation 30 is infeasible in the tested numerical LP. No full-domain candidate is emitted. This rules out the two sampled proposals within the tested fixed-feature, fixed-phase-representative model; it is not a bound on other arithmetic designs.

The sampled solver's original nested `full_domain_slack_units` means its supplied sample rows, and `worst_x` means row index plus one. These original receipts remain unchanged; the script now labels these values explicitly and maps the sampled index to the actual x. Full-domain rows are contiguous x, so that ambiguity does not apply there.

One full-input one-shot attempt was rejected before simulation because the default batch size 256 does not divide 3,133,452. A batch-4 attempt has incomplete output and no live matching process at the subsequent observation; it is not counted as PASS. A batch-2,044 probe passes and this batch size divides the full domain exactly (1,533 batches). The completed official batch-2,044 run is **PASS for all 3,133,452 inputs at one shot each**, cost **58,867.64184247379**, with empty stderr. This remains distinct from a full-domain 64-shot proof. Small receipts and their hashes are stored in [the evaluation folder](../../evals/2026-12-23-exp315/); binaries and the 35 MB feature array remain ignored.

Run from the workspace root with the pinned archive, official verifier and existing exp-257/261 helpers available:

```powershell
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-315/audit_invsqrt.py
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-315/audit_invsqrt.py --one-shot-all-x
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-315/width_gate.py
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-315/phase_gate.py
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-315/full_phase.py
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-315/check_results.py
```

Each analysis requires a fresh output directory and preserves previous receipts. Run the sampled phase gate before the full phase fit. Existing exp-257 `test_features.py` and `test_fit.py` both pass, covering the reused interpreter, guard and measurement handling, LP residual scan and exact angle serialization. No new submission is justified by this experiment.
