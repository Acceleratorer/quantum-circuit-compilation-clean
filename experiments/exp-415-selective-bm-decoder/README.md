# Exp-415: selective p3/p4 BM decoder tail

This experiment finishes the p3 and p4 branches after their existing BM-to-pivot stages and Exp-412 flag relocation. It uses a small selector-controlled swap tail instead of applying Exp-406's all-domain ratio decoder to off-branch BM states.

## Run

From the `tmp/github_publish` worktree:

```powershell
& 'D:\Code\Kaggle\competitions\Google Quantum AI\.venv\Scripts\python.exe' experiments\exp-415-selective-bm-decoder\selective_decoder.py
```

The script writes `result.json` plus one `.kmb` circuit for each branch.

## Result

The circuit was simulated on the same 768 checked BM states used by Exp-412: 256 exhaustive GF(4)-embedded prefixes and 512 GF(2^12) prefixes.

| Branch | Target states | Off-branch identity states | Peak Q | Static paid Toffolis | Phase flips |
| --- | ---: | ---: | ---: | ---: | ---: |
| p3 (`L=4`, shift `1`) | 4/4 decoded | 764/764 preserved | 78 | 110 | 0 |
| p4 (`L=0`, shift `5`) | 2/2 decoded | 766/766 preserved | 78 | 155 | 0 |

Both target branches return the original four-symbol prefix and leave every added wire clean. The off-branch words and added wires match their input values exactly.

## Circuit notes

- The relocated flag signature `added[27:30] = 111` uniquely identifies each selected branch in this corpus.
- For p4, the other branch's `added[26]` marker is normalized using its unique post-adapter signature, borrowed as selector storage, and restored after decoding.
- The decoder performs the three selector-controlled swaps, clears the selected flags, and uncomputes the selector from the zero linear/shift signature left by a decoded target.
- Exp-406's trailing-ratio operations are omitted because flags `111` disable their controlled arithmetic. Its inverse-stream/HMR and reverse-stream pair is an identity; Exp-411 separately round-tripped all 4,096 basis values for that pair.

## Limits

This is a branch-specific tail for p3 and p4. It does not decode p0, p1, or p2 and does not claim a complete BM-state decoder. Verification covers the 768-state basis corpus; superposition behavior and arbitrary 78-bit inputs were not tested.
