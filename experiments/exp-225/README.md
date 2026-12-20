# Exp-225 • Local affine replacements throughout InvSqrt

Run these commands with exp-208 and Kickmix.

```
python audit.py submission.zip
python affine.py submission.zip 65536
```

The packed simulator tracks computational basis values, classical measurement outcomes and nested conditions. Phase operations leave those values unchanged. At every executed CCX, it asks whether the control product is an affine function of the other wires. For CSWAP it tests the controlled difference, allowing the unchanged XOR of its two targets as a feature. For CCZ it permits arbitrary linear and quadratic phase terms over all wires. These are local replacements with the surrounding circuit fixed.

The audit inserts read-only copies of the gate activation mask, its three operands and each measurement outcome into extra wires. It then replays those outcomes through the packed simulator. All 1,781 gate masks and operands match Kickmix on 1,024 stratified inputs. The aggregate execution count is 1,466,033 and matches Kickmix's operation counter. This checks basis-state simulation, without checking the phase or proving the original circuit correct.

The larger screen uses 45,056 stratified random inputs, all inputs 1 through 8,192 and 12,288 uniform random inputs. No active gate admits a local affine replacement or quadratic CCZ correction. Forty-seven gates were inactive on this draw. Their absence supplies no evidence that deleting them would reduce mean cost or preserve correctness.

An initial prototype applied SWAP without the enclosing condition mask and produced false candidates near the end. After fixing the mask, those candidates disappeared. The recorded results use the corrected version and have passed the instrumented audit. No candidate archive or submission was produced.

See the [screen](../../evals/2026-12-20-exp225/summary.json) and [audit](../../evals/2026-12-20-exp225/audit.json).
