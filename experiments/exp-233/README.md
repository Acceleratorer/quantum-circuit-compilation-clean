# Exp-233 • Cubic phases and known-zero context in AND contraction

Run `python test_cubic.py`, `python cubic.py submission.zip result.kmb` and then `python ../exp-232/full_compare.py submission.zip result.kmb` with exp-208.

This extends exp-232 in two ways. First, CCZ phase operations may occur inside the candidate window. A conditional CCZ on the new HMR outcome contributes expected cost one half, with the current bit expression tracked through inversions. Deterministic conditions contribute zero or one. The synthesized phase and data map must have no remaining outcome dependence. Second, all wires proved zero by the existing conservative analysis can be substituted at the input. Complete the missing columns of the linear part to an invertible map. If the nonlinear direction is outside the known image, use it as a free column. The synthesized extension is required to agree only on that proved zero context.

The full screen detects 28 windows, including two beyond exp-232. Nineteen qualify. Every accepted replacement still costs one Toffoli-like gate and none improves expected count. The contextual binary uses 36 qubits, 960 reset lifetimes and 35,470 KMX instructions, so it is larger than exp-232's result in those latter measures. It is not selected as the portfolio inverse.

The zero-context replacements match their source windows on 256 random assignments with the proved zero wires fixed. The full circuit agrees in tracked phase on 16,384 sampled shots, restores x and clears scratch. The comparison includes 64 repetitions of every x from 1 through 64. The original default exp-232 build was also regenerated and its SHA-256 stayed 5029bacd9b150e33a9050e83df6930e7e281c03e82ac0dc4dfa0dcefcbe15175.

The small test includes two conditional cubic phases that cancel, allowing a synthetic AND/measurement window to contract to identity. It checks output, phase and executed gate counts on all five-bit basis states. One hundred independent four-bit completion tests enumerate the resulting linear map to check invertibility and agreement on its zero-input subspace. These are implementation checks, rather than a full official benchmark run.

[Screen and build results](../../evals/2026-12-20-exp233/summary.json) and [full comparison](../../evals/2026-12-20-exp233/full.json) are recorded. No archive or submission was made.
