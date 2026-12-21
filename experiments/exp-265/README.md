# Exp-265: Current InvSqrt route adapter

Run from the workspace root:

```
.venv/Scripts/python.exe tmp/github_publish/experiments/exp-265/test_adapter.py
.venv/Scripts/python.exe tmp/github_publish/experiments/exp-265/adapter.py
.venv/Scripts/python.exe tmp/github_publish/experiments/exp-265/contracts.py
.venv/Scripts/python.exe tmp/github_publish/experiments/exp-265/contracts.py --full
```

The read-only audit pins the current KMB SHA, records the KMX SHA, discovers the
last controlled routing region by gate semantics, and checks every one of the
128 flag assignments. It exports the actual physical control masks, selected
output bits, inverse lane maps and gate counts to `tmp/exp265/route_audit.json`.
The two ten-wire lanes agree on the full domain. Scratch wires q23 and q35 return
zero; q20 and q21 remain untouched. There are 14 CSWAPs per lane, 28 in this
region, and 54 in the full circuit. Phase gates are counted but not simulated.

The project runtime's Kickmix freshly converts the SHA-bound KMB and requires
exact line equality with the dumped KMX, normalizing only newline conventions.
Both byte hashes are recorded. The semantic region is zero-based half-open
`[30887, 31438)`. Active boundary observations occur after lines 30886 and 31362;
the remaining instructions through 31437 affect phases only.

`contracts.py` reuses the exp-257 bitset observer to establish the current
magnitude-class interpretation independently. A 1,060-input stratified sample
passed first. Then all **3,133,452 legal inputs** passed under each of three
specified HMR assignments: all zero, all one and seeded pattern 265. Each class
has constant flags; the selected output equals x, the selected input equals the
extracted inverse route applied to x, and both scratch boundaries are zero.
Full audits took 6.17, 7.25 and 6.76 seconds respectively. These are three fixed
measurement histories, not an exhaustive history check.

For class `j`, `4^j <= x < 4^(j+1)`, clipped at 3,133,452. In physical flag order
`[25, 26, 28, 29, 31, 32, 33]`, the current class profiles are
`[75, 50, 2, 117, 69, 60, 4, 112, 64, 40, 0]`. They differ from the exp-221
encoding. `tmp/exp265/contracts_full.json` exports these verified profiles,
partial-domain inverse lane columns, and all 127 distinct achievable parity
cuts with their physical flag masks. Columns map output x to the input of this
current routing region. The class domain spans its low `min(22, 2*j+2)` bits;
each ten-wire lane uses the low `min(10, j+1)` columns. The map and cuts are
recomputed from current profiles, without the old cut-construction formula.

The standalone route audit deliberately makes no magnitude interpretation;
the separate contracts report supplies that evidence. No route search runs.
Phase gates are counted, but neither route-phase equivalence nor changes to
upstream encoding are certified. The shared observer computes phases internally;
this experiment makes no phase-accuracy claim.
