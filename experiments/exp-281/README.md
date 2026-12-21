# Exp-281 — Compare the verified InvSqrt parent and update

Compared the pinned exp-25841ac and exp-2792dc binaries by fresh Kickmix text dumps, static statistics and two fixed measurement histories. This is a source/count audit, with no hybrid rewrite or local-equivalence claim.

Both have 1,621 static Toffoli-like gates, confirmed independently by Kickmix. The text alignment replaces ten CCX instructions in one Toffoli-sequence block; operands change, without changing the total. The complete text diff has 41 regions. It removes 22 CX, 50 CZ, five X, three HMR, one Z and one NEG, and adds one PUSH/POP pair, giving 80 fewer operations overall.

The complete ordered Z_POW instruction list remains identical. That includes the 33 arbitrary rotations counted by the full verifier. Identical instruction strings do not establish equality of their intermediate wire functions.

The first text difference starts at one-based line 15,855 in both dumps. The earlier exp-261 rank witness at zero-based line 341 therefore lies in an identical register/instruction prefix, so its fixed-history witness transfers to this same intermediate encoding in the new circuit. It remains an affine-encoding restriction at that point, not a general quantum-width bound or an exclusion of reordered computation.

For fixed all-zero measurements, active Toffolis change from 1,363 to 1,362; fixed all-one measurements retain 1,485. These are two specified histories, not a proof of an expectation over every history. The independent full verifier measurements supply the actual cost evidence: mean Toffolis improve from 1426.7501585561627 to 1426.2496119445502 on the respective default runs, and total InvSqrt cost improves from 59893.773200875556 to 59875.75300325285.

The [record](../../evals/2026-12-21-exp281/summary.json) pins both binary and freshly dumped text hashes, stores opcode differences and aligned source ranges, and records the two fixed-history counts. All indices in text-diff ranges are zero-based and half-open; instruction listings use one-based source lines. The dumps normalize newline conventions independently of earlier saved KMX files.

```powershell
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-281/diff_invsqrt.py
```

Use a fresh `tmp/exp281/summary.json`. Only the identical-prefix rank witness transfers here; later identity and width screens still need source-specific checks. Any further rewrite needs its own contracts and validation.
