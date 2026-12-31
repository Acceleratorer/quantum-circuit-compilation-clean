# exp-375: four-symbol complete-state resource floor

This experiment checks the smallest fixed-width BM continuation state after `S0..S3`, omitting only the known constant coefficients `C0=B0=1`. The complete payload is `C1..C4`, `B1`, `L`, `shift-1`, and last discrepancy: 78 bits.

Run from `tmp/github_publish`:

```powershell
..\..\.venv\Scripts\python.exe experiments/exp-375-dqi-prefix-four-complete-state/resource_floor.py
```

The check round-trips 64 deterministic states through the packed layout and exhaustively checks 256 four-symbol prefixes over field values 0 through 3. It includes all-zero and degenerate prefixes, verifies a `C4` witness, and finds two prefixes with equal `C,L,shift,last` but different `B1`, so `B1` is needed for a complete continuation state.

## No-go

The 840-bit live syndrome bank plus the 78-bit complete state needs at least **918 qubits**, 18 above the 900 cap before arithmetic scratch. No native circuit was synthesized, so paid Toffolis and quantum cleanup/phase checks are not applicable. The classical packed-state comparison passes; this does not estimate a circuit score.
