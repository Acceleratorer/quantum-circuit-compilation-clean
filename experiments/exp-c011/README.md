---
id: exp-c011
title: The public inverse 9471ca02 has no local saving either
task: invsqrt
status: done
date: 2026-12-28
---

## Question

Our inverse is now the public `9471ca02` (58,537.84, Toffoli 1,387.00, Q 36, 33 rotations). One expected Toffoli-equivalent less is worth about +0.007 points. Does it still have a gate, repair or wire that the exp-c007 tools can remove?

## Method

The circuit was converted to `.kmx` locally. Every tool runs on this computer in about a minute.

| Tool | What it asks |
|---|---|
| [`blocks.py`](blocks.py) | Expected paid gates per top-level conditional block over random outcomes |
| [`quad.py`](quad.py) | At every sixth value gate, how many wires are zero, and how many affine and quadratic relations the 36 wires satisfy (4,096 legal x, all outcomes 0) |
| `../exp-c007/reuse.py`, `phase.py`, `ledger.cpp` | As in exp-c007: rebuildable products, quadratic CCZ signs, free repairs |

## Results

- **Blocks:** mean Toffoli 1,387.105 over 4,000 random traces (verifier 1,387.000), 1,531 static paid gates. 83 conditional blocks hold 86.3 expected Toffolis.
  - The largest group is 14 repeated adders at lines 12998–15374. Each has three carry repairs of 0.5 each, 21 Toffolis in all.
  - The other large ones are the b399 pair (8.2 + 7.9) and the b666 adders (7.2 + 7.7).
- **Reuse:** 0 hits among 1,329, 1,427 and 1,382 executed value gates (traces 0–2).
- **CCZ signs:** every executed CCZ site needs its gate.
- **Repairs:** 87 needed, 992 free (131,072 x, span 22,064). The ledger leaves some paid branches unlisted (b642, b643, b636, b637, b632, b666, b284). They are computation branches or a classical flag (b284 is only toggled by `BIT_INVERT`), not sign repairs, so nothing is removable.
- **Width:** from line 8,513 to 10,792 (paid gates 438–606), and at 15 other checkpoints, all 36 wires are affinely independent and none is zero. One wire less would need a redesign of that stretch, as found in exp-c007.
- **Rotations:** Toffoli-equivalent minus Toffoli is 239.05, which is 7.2 per rotation. One rotation less would be worth about +0.05 points, but exp-c007 showed that no rotation can be dropped at the current precision.

## Conclusion

No submission. As with `064a11bf`, the gains left are redesigns:

1. A cheaper repair scheme for the 14 repeated adders (21 Toffolis).
2. A shorter b399 or b666 branch pair.
3. Fewer rotations through more precise arithmetic.
4. 35 wires through the lines 8,513–10,792 stretch.

## Follow-up: the 14 repeated adders (lines 12998–15374)

Each adder computes carries k1…k7 (and a top gate on k7) in the four ancillas q32–q35. A carry is erased with a free CZ if the carry before it is still alive. Otherwise, with probability 1/2, the earlier carry has to be rebuilt: 1 Toffoli per missing carry. Here the even carries k2, k4 and k6 are left without their predecessor, which costs 3 × 0.5 = 1.5 per adder, 20.5 for the 41 repairs.

- [`pebble.py`](pebble.py) searches every compute and erase order (Dijkstra) for the cheapest expected repair cost with A wires. For 7 carries the cost is 2.5, **1.5**, 1.0, 0.5 and 0 for A = 3 to 7. The circuit's schedule is optimal for 4 wires. Each extra wire would save 0.5 per adder, about 7 Toffolis (+0.05 points) over the 14 adders.
- [`spare.py`](spare.py) counts affine relations among the 36 wires at every op of the first adders (2,048 x; outcomes all 0 and random). At the peak of each adder (for example lines 13359–13364 and 13373–13385) there are **none**: all 36 wires are independent, so a fifth carry wire does not exist.
- The three repairs of one adder are cubic phases on disjoint sets of variables: k1·(a2⊕b2), k3·(a4⊕b4), k5·(a6⊕b6). Their sum has cubic rank 3, so no shared CCZ can pay for two of them.

The adders are optimal under this model. A saving needs one data wire freed during the adders, which means changing the arithmetic before them.
