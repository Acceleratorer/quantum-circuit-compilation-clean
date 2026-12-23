---
id: exp-f187
title: Maximize V11 phase synthesis margin with fixed gate topology
task: invsqrt
status: done
result: Joint slack gain below 0.001 percent. Five single-angle deletions rejected.
date: 2026-12-23
---

## Hypothesis

The V11 rotation angles may admit a larger minimum absolute margin or elimination of a tiny rotation after joint optimization. Either would reduce the synthesis cost.

## Prediction

Expect the 33-rotation margin to improve by less than 5 percent over V11 and removal of the smallest rotation to be infeasible. Promote only a verified lower cost at Q36.

## Method

Instrument all 36 Z_POW sites with distinct binary phase weights. Extract their activation bits and the residual sign from kickmix on every valid input. Cross-check original phase reconstruction on a separate sample. Compute official targets and tolerances. Use a cutting-plane linear program in units of 1e-12 turns to maximize the minimum absolute slack on the current phase branch, fixing Clifford and T angles. Screen removal of small rotations and recheck residuals against all inputs. Require the uninstrumented default verifier before promotion.

## Results and conclusion

The prediction held. The [full-domain fit](results.json) estimated a minimum margin increase from 2.1600673 to 2.1600824 trillionths of a turn. The baseline minimum absolute slack is at x = 957, distinct from the worst relative error at 27. The 4,096-input reconstruction check differed by at most three units of 2^-64 turns. Treat the tiny estimated gain as immaterial. All five individual deletions had negative upper bounds on the restricted input sets, with the other angle changes bounded by 1e-8 turns. No promotion.

Run extract.py then fit.py with the repository Python and exp-f183 binary restored. Results use trillionths of a turn and zero-based Z_POW indices. Lower bounds evaluate a trial vector on all inputs. Upper bounds solve the active subset. This is a numerical screen.

## Status

2026-12-23 complete. Test complemented rotations separately.
