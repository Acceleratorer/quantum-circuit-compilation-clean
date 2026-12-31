# exp-379: in-place prefix code and injectivity screen

The four-symbol complete BM state occupies 78 explicit bits, but it is computed from a 48-bit prefix. This screen checks full-state collisions over all 256 GF(4) prefixes of length four and 256 deterministic GF(2¹²) prefixes. Neither sample has a collision; this is not a proof of GF(2¹²) injectivity. The information-theoretic lower bound for any reversible code of all four-word prefixes is 48 bits.

The native proof-of-concept encodes the first two symbols in-place as `(S0, S1/S0)` when `S0 != 0`, otherwise `(0, S1)`. This 24-bit pair determines the complete two-symbol BM state. `S2,S3` stay as residual words. The inverse restores all four original words.

Run from `tmp/github_publish`:

```powershell
..\..\.venv\Scripts\python.exe experiments/exp-379-dqi-inplace-prefix-code/inplace_codec.py
```

## Result

- Full-state collision screens: 256/256 unique states over GF(4), and 256/256 over deterministic GF(2¹²) cases.
- Native two-symbol in-place encode matches its field formula on 64 deterministic pairs; encode/decode restores the four words with clean scratch and zero phase flips.
- Forward prototype: 86 qubits, 237 static paid Toffolis. Roundtrip: 86 qubits, 474 static paid Toffolis.

The four-symbol full-state mapping has no observed collisions, but remains unproven over GF(2¹²). A native 48-bit code for the complete four-symbol state has not been built.
