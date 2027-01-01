# Exp-411: controlled HMR feasibility

## Question

Can a streamed inverse and its reverse run only on a selected branch while HMR still clears its measured register on both branches?

## Result

The general selector wrapper passed an exhaustive 12-bit computational-basis round trip. The first successful borrowed-workspace budget was 27 wires. Including one selector and twelve data wires, the circuit used Q=40 and 3,334 static paid Toffolis. For both selector values and all 4,096 data words, it restored the data, left the borrowed workspace clean, and reported zero phase flips.

The builder needed 6 clean wires at one allocation point, so budgets 25 and 26 failed; 27 was the first successful build. The wrapper controls the streamed inverse gate by gate, which makes this a correctness and width probe rather than a low-cost implementation proposal.

## What the small transfer showed

The six-bit Fredkin transfer uses Q=13 and 18 paid Toffolis. It preserves off-branch data and clears the scratch register. HMR still runs on the off-branch clean scratch: all 64 off-branch transcripts were nonzero in the sampled six-bit words, while no off-branch phase flips occurred. The active branch had 31 phase flips before any streamed-inverse correction.

This is why a controlled cleanup must account for transcript-dependent phase corrections even when it preserves off-branch data.

## Coherence argument and limit

The installed simulator only initializes computational-basis registers; the public `CircuitBuilder` API has no Hadamard or general state-preparation gate. Direct selector-superposition evolution is therefore untested.

For a computational-basis word `x`, X-basis HMR produces each `n`-bit transcript `m` with probability `2^-n` and contributes phase `(-1)^(x dot m)` before resetting the measured word. On the inactive branch, the guarded scratch is clean (`x=0`), so HMR has the same uniform transcript distribution and contributes no data-dependent phase. The wrapper gates transcript-dependent corrections with the selector. If each HMR in a target circuit has this same per-record scalar-identity behavior, the correction cancels the active-branch phase, the inactive branch has no such phase, and the record does not reveal the selector.

That reasoning is conditional on the same structure holding at every measurement in the target circuit. The measured round trip supports the argument on all computational-basis inputs; it does not directly establish behavior on coherent superpositions or prove that a complete BM S2 suffix has the same structure.

## Reproduction

From the prepared repository root:

```powershell
& '..\..\.venv\Scripts\python.exe' 'experiments\exp-411-controlled-hmr-feasibility\controlled_hmr_probe.py'
```

Machine-readable measurements are in [`result.json`](result.json).
