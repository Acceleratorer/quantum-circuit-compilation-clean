# Exp-324: Full-domain screen of the 33.91788 public InvSqrt

Two public notebooks advertising 33.91788 expose the same `submission.zip` byte hash. Only its numerical `invsqrt.kmb` and Chemistry NPZ were opened; DQI and all other family members were left opaque. The new InvSqrt hash is `f242c802...`, with 36 qubits, 1,513 static Toffoli-like gates and 33 rotations. Its Chemistry NPZ exactly matches the current retained factorization.

The unchanged official InvSqrt verifier passes all **3,133,452 legal x at one shot each** with batch size 2,044 and one worker: cost **58,696.253577071926**, 1,513 maximum Toffoli-like gates and empty stderr. The current InvSqrt whole-domain one-shot receipt costs 58,867.64184247379, so this is a verified component reduction of **171.388064907** at identical scope. The limited 64-shot check also passes at cost 58,696.566256667335.

The archive builder downloads existing COMPLETE submission 60324981, replaces only `invsqrt.kmb`, preserves the other 17 members byte-for-byte and records both archive hashes. Two authorized Kaggle upload attempts completed transfer but returned HTTP 400 when creating the submission; neither produced a submission reference. No leaderboard score is claimed for this archive until Kaggle accepts it.

```powershell
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-324/verify_new.py one-shot --workers 1 --output tmp/exp324/one_shot
```

The one-shot receipt, limited receipt, archive audit and API failure record are in [the evaluation folder](../../evals/2026-12-23-exp324/). The full 64-shot verification was not started after the all-input one-shot result; no full64 PASS claim is made. The candidate ZIP remains local staging evidence and was not accepted by Kaggle.
