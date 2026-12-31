# Exp-401 — p=0, q!=0 BM branch-domain rewrite

This circuit rewrites the p=0,q!=0 branch from Exp-393's pivot-ratio code into the canonical BM state. With `alpha=w/q`, the state is `C1=r+alpha`, `C2=q+alpha*r`, `B1=r`, `L=2`, `shift=2`, and `last=a*q`.

The compiled circuit peaks at **Q=78**, borrows **22** workspace qubits, and costs **1,308 static paid Toffolis**. Its 64 deterministic cases match the classical BM state and branch decoder; every added output bit matches, and there are zero phase flips. See [`result.json`](result.json).

This artifact is verified only on the p=0,q!=0 branch. It does not claim identity behavior outside that branch, the 64 cases are not an exhaustive GF(2^12) proof, and this circuit is not composed with the other six branches.

## Reproduce

```powershell
.\.venv\Scripts\python.exe experiments\exp-401-p0-qnonzero\p0_qnonzero_branch.py
```

The script writes an ignored KMB artifact and the JSON receipt beside itself.
