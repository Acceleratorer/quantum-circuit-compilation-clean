---
id: exp-c018
title: 35-qubit inverse square root - no local route from the current circuit
task: invsqrt
status: done
date: 2027-01-02
---

## Question

Can the current inverse square root (`c821176a`, 36 qubits, cost 58,449) lose one qubit? At equal Toffolis 35 qubits would be worth about +0.32 points; break-even is about 45 extra Toffolis.

## Measurement

Source: the text schedule in the Kaggle dataset develuse/vqcc-circuit-generators-from-source (Apache-2.0), which compiles to the same circuit. [`live.py`](live.py) simulates it on 4,096 inputs (expects the dataset unpacked in `kit/`).

- All 36 wires are in use at 4,301 points, in 451 separate stretches.
- In 407 of those stretches there is at least one point where the 36 wire values are linearly independent (with the constant), so no wire can be parked as an XOR of the others.

## Conclusion

Freeing a wire needs nonlinear uncompute and recompute in about 407 stretches on a budget of about 45 Toffolis, unless the arithmetic itself is redesigned. The dataset's own note `inv-09` reports that lossless merges to 35 cost more than the break-even (their result, not re-run here). The worst-case error already sits at 0.999 of the tolerance, so dropping a precision bit is not free either. No 24-qubit shortcut: that public circuit costs 2,902,039, about 50 times more.

Closed. Reopen only for a new arithmetic design of the inverse square root.
