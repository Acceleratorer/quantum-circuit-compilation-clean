# Exp-445 · Moving InvSqrt phase corrections

The [Exp-419](../exp-419-invsqrt-c821/README.md) c821 component remains byte-identical to the InvSqrt member of submission 60808334. This extends [Exp-444](../exp-444-invsqrt-span/README.md) by allowing corrections from multiple locations and testing simultaneous elimination.

## Timing matters

[Window results](causal.json) cover all 28 active CCZ instructions in a seeded 131,072-shot value trace. Indices are zero-based KickMix text lines. A CCZ contributes the product of its three wire values on enabled shots. Candidate phase terms include a constant, all wires and every pairwise product, allowing NEG, Z and CZ corrections across time. New columns are added when a wire changes.

A relaxed search reaches back 256 lines and forward through 192 subsequent lines. It finds sample fits at 25 sites. Starting instead after the most recent recorded write to each required condition leaves **zero fits**. The two near-tail sites 33513 and 33524 use all active shots because smaller samples produced spurious fits. The other sites use up to 8,192 seeded active rows. The cutoff conservatively treats each syntactic write as a potential update. Rewriting condition logic is outside this test.

## Joint elimination

[Joint results](joint.json) use 65,536 consecutive low inputs and 8,192 random inputs. Adjacent active CCZ sites at most 64 lines apart are grouped transitively. For each group, build one GF(2) span of quadratic terms masked by each original guard from its last write through 32 lines after the last site. The model even grants free guard retention through subsequent writes and intermediate swap values.

| Group start | Sites | Quadratic span rank | Added cubic rank |
| ---: | ---: | ---: | ---: |
| 20179 | 2 | 1,476 | 2 |
| 20450 | 2 | 1,210 | 2 |
| 20744 | 2 | 1,415 | 2 |
| 33513 | 11 | 4,342 | 11 |

The full rank increments exclude every nonempty subset of each group from the tested span on these traces. This leaves changes to the measurement schedule, new classical predicates and nonlinear intermediate values open. No candidate was generated.

## Reproduce

Use the project Python environment with the pinned Exp-419 KMB present.

~~~powershell
python -B experiments/exp-445-phase-window/window.py
python -B experiments/exp-445-phase-window/joint.py
~~~
