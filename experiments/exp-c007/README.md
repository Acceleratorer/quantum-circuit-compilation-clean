---
id: exp-c007
title: No free Toffoli, repair or rotation in the inverse and the loaders
task: invsqrt, dfthcsos
status: done
date: 2026-12-26
---

## Question

One mean Toffoli less in the inverse is worth about +0.007 points, which would put us above the silver line (33.95338 against our 33.95324). Without changing what the circuits compute, can any of the following be removed or made cheaper?

- a Toffoli-like gate of the inverse `064a11bf`;
- a paid sign repair of its measurement-based uncomputation;
- one of its 33 rotations, or their synthesis cost;
- a CCX of the 15 loaders of table `c51abff3`.

## Method

Every tool simulates the circuit bit-sliced over many inputs. Measurement outcomes are fixed per trace: trace 0 has all outcomes 0, trace 1 has all outcomes 1, and trace 2 has random outcomes.

| Tool | Test |
|---|---|
| [`reuse.py`](reuse.py) | Can the product of a CCX or CSWAP be rebuilt for free in its window? The window holds affine functions of the wires, pairs of the wires the gate would have to toggle, and products computed by other gates in the window. It goes back as long as the wires have a spare affine dimension. exp-f190 tested only the wires live at the gate. |
| [`phase.py`](phase.py) | Is the cubic sign of a CCZ a sum of quadratic signs (CZ, Z) available after its condition bits are known? |
| [`ledger.cpp`](ledger.cpp) | Walks the whole inverse backward. For each measured garbage g, is the repair (-1)^(b·g) a sum of products of two wires live together at some later time? This includes the wires of later measurements before they are measured, which lets repairs be shared. |
| [`phasemap.cpp`](phasemap.cpp), [`margin.py`](margin.py), [`drop.py`](drop.py) | Split the phase of every x into a Clifford+T part and the 33 rotation terms. Then solve the linear program that maximizes the verifier's margin min(tol − \|error\|) over the angles, and test removing each rotation whose angle is within 10⁻⁵ half turns of a T angle. |
| [`loader_inputs.py`](loader_inputs.py) | Start states of the loaders on all 1,219 addresses (selection and the previous batch's words), for `reuse.py --inputs`. |

## Results

[`results.json`](results.json) holds the numbers.

- **Value gates, inverse:** no hits among 1,329, 1,430 and 1,380 executed gates (traces 0–2, 32,768 legal x), with backward windows of up to 2,314 ops.
- **Value gates, loaders:** no hits among the 3,217 CCX of the 15 loaders, on every address and in all three traces. The windows cover the whole circuit (up to 40,000 ops back) and span 128–284 of the 1,219 dimensions, so the test has room to find a hit.
- **CCZ signs:** all 25 executed CCZ sites need their gate (16,384 x, three traces).
- **Repairs:** 88 of the 1,063 measurements executed in trace 0 need a paid repair (131,072 x; the free products span 21,999 dimensions). In the file, 108 measurements feed a paid gate. Some of them share one branch, and some sit inside repair blocks that trace 0 does not run.
  - The only top-level outcome the ledger calls free that feeds a paid branch is b126. It selects the b636/b637 branch together with b610, which is needed.
  - So freeing it would mean redesigning that branch, not deleting a gate.
- **Rotations:** the phase map reproduces the verifier: worst |error|/tol 0.998744, the same as the official 0.99874374.
  - The margin is 4.46501·10⁷ units of 2⁻⁶⁴ turns, 7.2% of the smallest tolerance. It binds at x = 2,156,114.
  - The margin LP returns the current angles, so their tuning is already optimal.
  - Dropping any of the 19 small-angle rotations makes the margin negative. The closest case is line 12780 on q0, at −6.5·10⁷ units.

## Controls and fixes

- **Positive control:** inserting a product that is already available into loader 3 (`CCX q5 q4 q120`, `CX q120 q57`, `CCX q5 q4 q120` after line 116) gives the expected 3 hits.
- **Conditions:** a bit toggled by `BIT_INVERT` under a condition is known only from that point. The first version treated it as always known, and that produced the two false CCZ candidates at lines 13044 and 21924.
- **Products on written wires:** the first versions of `ledger.cpp` and `phase.py` let a value gate add p·y for the wire y it writes. That product is cubic (the CCZ that a CCX hides).
  - The extra products made the span too large, so the first ledger result of 85 needed repairs was only a lower bound.
  - The fixed ledger finds b154, b610 and one more outcome needed as well. Since the span only shrinks, the "needed" verdicts of the first versions stay valid.
- **Windows build:** `ledger.cpp` and `phasemap.cpp` must be linked with `-static`. Otherwise MinGW loads Git's `libstdc++-6.dll` and the program crashes on exit.

## Conclusion

- Within these moves, the inverse `064a11bf` and the loaders of `c51abff3` are locally optimal: no gate can be deleted, no repair is free, and the rotation angles and count are already the cheapest the verifier allows for this arithmetic.
- There was no submission.
- A further saving would have to come from a different computation. Examples are a cheaper carry or branch structure for the shared repairs, or higher-precision arithmetic that widens the 7.2% margin. Each doubling of the margin is worth 18.5 T (0.56 T for each of the 33 rotations), about 4.6 Toffoli-equivalents.

Reproduce (local, light): `reuse.py`, `phase.py` and `loader_inputs.py` take seconds to a minute. `ledger` on 131,072 inputs with 10 threads takes 3 min 40 s. `drop.py` takes 6 min single-threaded.
