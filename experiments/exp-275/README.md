# Current InvSqrt active-gate identity screen

Result: **zero identity-on-data deletion candidates** after tracing every legal
`x = 1..3,133,452` under fixed measurement patterns `0`, `1`, `275`, and `276`.
The 5,113-input smoke screen found 14 apparent identities; all disappeared on
the full input domain. Runtime for both stages together was 33.145 seconds.

This is a fresh audit of `tmp/exp258/invsqrt.kmx`, not an inherited result from
the old exp-146 source. No circuit was rewritten.

| Pinned artifact | SHA256 |
| --- | --- |
| Current source `tmp/exp258/invsqrt.kmx` | `be09b25a3bbfb4b0904558130dd88d1497859db68a11faa6261cfaf553a556b0` |
| Current binary `tmp/exp258/inputs/invsqrt.kmb` | `41ac27107e5494356d00fc8f5533ee6ef4729b0d3546183e10b5016c8806f18b` |
| Reused exp-257 tracer | `51d47ffeac7a5d5a52f0ba09ff1f6a0a0468ac1f671447e81d209f55b8bdbcee` |
| Sorted smoke inputs, little-endian uint64 | `404d3a341a3647036780e58026a266ee1f6faf61df2fd6d7cbd3e6cfcb72ab96` |

The smoke contains 2,557 evenly spaced inputs including the domain endpoints,
with distinct random inputs added using NumPy seed 275 until it contains 5,113
inputs. JSON contains the precise active and never-active source line lists.

The observer is called only after an active operation. It checks the packed
bitsets `a & b` for CCX, `a & b & c` for CCZ, and `control & (a ^ b)` for CSWAP.
These values are unchanged by their corresponding operation, so observing them
after execution is valid. Inactive gates never contribute zero-action evidence.
Across the four histories, 1,515 of 1,621 static Toffoli-like gates were observed
active. Each of those 1,515 has nonzero action for at least one input/history.
The remaining 106 gates were never active in these four histories; these are
reported separately and are not deletion candidates.

Pattern 0 forces every HMR measurement to 0, and pattern 1 forces 1. Patterns
275 and 276 use the tracer's seeded binary outcomes. **This samples measurement
histories; it is not an all-histories proof.** The full stage covers every legal
input for these four histories only. No native verifier was rerun because no
candidate change was made.

Verification used the existing project environment with no installs:

```powershell
.\.venv\Scripts\python.exe tmp\github_publish\experiments\exp-275\test_identity_audit.py
.\.venv\Scripts\python.exe tmp\github_publish\experiments\exp-275\identity_audit.py
```

The test exhaustively checks all eight scalar assignments for all three gate
action formulas and their post-operation invariance, then checks a synthetic
trace with direct conditions, inherited guards, both fixed measurement values,
and a never-active conditional. Both commands passed. Audit results are in
`tmp/exp275/identity_audit.json` and the [archived evaluation](../../evals/2026-12-21-exp275/identity_audit.json).
The runner preserves an existing output artifact.
