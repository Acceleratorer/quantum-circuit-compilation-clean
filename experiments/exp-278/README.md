# Exp-278: Exact discrete Chemistry tree gauges and bounded loader proxies

The current75-angle Givens tree has a **32-dimensional exact discrete gauge**:
75 angle-pi toggles are constrained by43 independent orbital-sign equations.
All five generated representations preserve every decoded row vector up to
an analytically determined global sign. The bounded compiler proxies produce
no improvement over the retained parent slots.

This extends exp-247's earlier sign-equivalent encoding work. Here correlated
pi-only toggles preserve the lower word bits and the low-address quadrant-code
property, rather than folding individual angles and changing fractional bits.

For angle j on edge `(a,b)`, sign masks evolve by `s[a]^=1<<j; s[b]=s[a]`,
where b is newly introduced. A toggle mask g is a gauge when all
`parity((s[i]^s[0])&g)` vanish. Exact binary elimination produces43 pivot
columns,32 free columns and a systematic kernel basis with an identity
restriction on the free columns. Each low address selects its own kernel
element; no continuous fit or approximation is involved.

The existing quadrant codes `f=((word>>6)^(word>>5))&1` depend only on global
row address modulo16 across all1,219 rows and75 columns. Toggling word bit6
changes f while preserving every other word bit. Arbitrary target functions
can be assigned on the32 free columns, and the remaining toggles are solved
from the kernel basis. All resulting code functions remain low-address-only.

Five bounded variants were tested:

| Variant | Slot0 | Slot7 | Slot14 | Proxy sum |
|---|---:|---:|---:|---:|
| Original rebuilt |269|264|229|762|
|32 free code columns zero |269|269|234|772|
| Cycling low monomials of degree3/4 |269|269|234|772|
| Deterministically shuffled cycle, seed278 |269|269|234|772|
| Free codes copied from original column j-5, first5 zero |269|264|229|762|
| Retained parent circuits |244|239|199|682|

Each variant first passed all1,219 official `reconstruct_u_vectors` checks
against the predicted signed source vectors, at maximum absolute tolerance
1e-12. U is multiplied by the corresponding source-row global sign for
two-body rows. W, H2_I, fixed shifts and tree edges remain bytewise equal as
arrays. No full official metric run is needed for this representation check;
none was launched. Clearing all75 f functions without restricting toggles
to the kernel is explicitly rejected by a test:760 rows change physically.

Only after invariance passed were the three selected loader slots compiled
with BLTC's unmodified ThemBones compiler, brot7, J5, four low bits, seed0,
effort1. `builders.thembones_module(7)` pins compiler SHA-256
`b183352b347455bd121c2e3cd5587f72b82ebfb1c94b0ccce494c5c16465f04f`.
Every one of the15 unique proxy circuits passes exact BLTC replay in both
directions, including phase and scratch, on every legal address. Kickmix
independently agrees with each compiler Toffoli count; widths are at most126,
below the128 cap. The fifth variant reused hash-checked prior trials and
compiled only its three new proxies. No higher compiler seed or effort
search repeats exp-244.

A gauge changes the entire15-slot table. Proxy sums are selection heuristics,
not full-family prices. No generated proxy beats its corresponding retained
parent slot, so no full-family compile or submission archive is produced.
The retained parent's3,220-gate loader total is unchanged.

Source NPZ SHA-256 is pinned to
`06e259ba9cfda30b26905149977e8ab8e0bf294247a00de488081d7c73e69e30`.
`tmp/exp278/summary.json` stores kernel masks, systematic free/pivot columns,
all variant hashes/signs, compiler provenance and replay/count evidence.
Variant NPZ files and proxy KMX files remain under ignored `tmp/exp278`.

```
$env:OPENBLAS_NUM_THREADS='2'
.venv/Scripts/python.exe tmp/github_publish/experiments/exp-278/test_gauge.py
.venv/Scripts/python.exe -u tmp/github_publish/experiments/exp-278/gauge.py --compile-proxy
```

Existing proxy checkpoints are reused only after source/settings/NPZ/KMX
hash checks. Tests verify every kernel basis vector, systematic coordinates,
random free-code targets and analytical signs independently through the
official vector decoder, plus the invalid all-f-clearing counterexample.
