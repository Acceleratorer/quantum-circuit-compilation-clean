# Exp-444 · InvSqrt single-gate replacement screen

The c821 InvSqrt member of submission 60808334 matches the [Exp-419 rebuild](../exp-419-invsqrt-c821/README.md). Use that pinned local KMB to reproduce.

~~~powershell
python -B experiments/exp-444-invsqrt-span/screen.py
python -B experiments/exp-444-invsqrt-span/prune.py
~~~

## Scope

[Two seeded panels](result.json) each use inputs 1 through 65,536 and 65,536 random inputs with independently sampled HMR bits. The value replay tracks the 36 quantum wires as bit vectors, including conditional operations, and checks restoration. It ignores phase when tracing controls.

At each executed CCX or CSWAP, test whether its target increment is in the GF(2) span of the constant and all live wire values. For a controlled swap the increment is the control times the XOR of both data wires. For CCZ test whether the phase bit belongs to the enlarged span including all quadratic products. A failed fit on a subset suffices to rule out one fixed expression on that trace.

Each panel exercised 1,484 CCX, six CSWAP and 28 CCZ sites. None fit. This leaves joint rewrites, expressions conditioned on additional classical bits and changes to arithmetic scheduling open.

## Static versus executed cost

The only four references to b632 are conditions. It starts at zero and is never assigned. The inactive sites in both panels coincide with the 23 CCX and two CCZ removed by pruning those branches.

[KickMix comparison](prune.json) on 8,192 inputs found identical restored values and shot phases for all three variants. Pruning lowers the static count from 1,543 to 1,518. Keeping the HMR and condition skeleton gave exactly the original executed counts. Removing the entire branches changed the counts by +293 Toffoli-like operations and +50 T-like operations across the batch, consistent with a change in random draws. There is no demonstrated mean cost reduction. No archive was submitted. These tests compare against the parent and do not verify its approximation over the full domain.
