---
id: exp-f205
title: Exchange recomputable high products for complete masked controls
task: dfthcsos
status: done
result: 3653 CCX per pass at Q405. Five loaders improved.
date: 2026-12-23
---

## Hypothesis

The last five omitted products in ten exp-f200 loaders can be restored in batches. Compress each batch of output operands together with the controls for omitted products. Temporarily erase recomputable high products via HMR and restore them between batches.

## Prediction

At least four loaders improve over exp-f204 and the total falls below 3660 CCX per pass at Q405. Reject any change failing full XOR, phase, alternate word or verifier checks.

## Method

Measure ranks of operand demands modulo the first cache and identify inexpensive high products independent of those demands. Group outputs by their dependence on the last five products and share cached functions across groups where possible. Reuse the verified exp-f204 components elsewhere. Require default chemistry verification and hash-based portfolio assembly for any promoted result.

## Deviations

2026-12-23 the initial rank screen showed that each full batch already needed almost every scratch wire. Instead of erasing individual high functions, encode five omitted products by XORing each into a subset of existing scratch wires. The last batch can sometimes be measured directly.

## Results and conclusion

Both predictions held. [Plans](plans.json) replace five loaders and retain ten exp-f204 binaries by digest. [Default chemistry](verifier.log) passed at cost 260,545,736.67, Q405 and 78,016 shots. The [certificates](proofs.json) cover every valid address and arbitrary target bits. [Alternate probes](checks.json) found no disagreements.

| Loader | Exp-f204 | Exp-f205 |
|---|---:|---:|
| 3 | 221 | 220 |
| 9 | 231 | 219 |
| 10 | 231 | 222 |
| 13 | 231 | 219 |
| 14 | 231 | 219 |

For each batch the [solver](encode.py) finds a binary matrix M mapping the five omitted values z into the 82 cached wires c. A control reading a subset u of the encoded wires reads u·c XOR (uM)·z. Constrain uM to the requested five coefficients and set it to zero for the controls used to generate z. Changing one column costs one CCX with linear fanout. The fanout also supplies any direct output contribution on first use.

Returning to the original cache cost 3,660 CCX overall. Restricting the last update to a suffix and solving its measurement phases with products of earlier wires saved seven more. The search is heuristic. Early attempts starting the suffix at index 103 failed the phase solver. The final search limits the start to indices 110 through 113 and checks every repair.

## Reproduction

Follow the [public source restoration guide](../../module/public-portfolio.md) including the exp-f204 build. Reuse the exp-f188 inverse and M15 reports by digest. Sources include Maoxin123 and Moran Zavdi. Run build.py, then the isolated default chemistry verifier and assemble.py. No submission.

## Status

2026-12-23 verified locally.
