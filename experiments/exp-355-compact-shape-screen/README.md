# Exp-355 — compact Chemistry shape loader gate

## Decision

The mapped 588-address proxy does not clear the total-angle Toffoli gate in any
capacity-feasible `lb=4..7`, `J=6..10` planner cell. The best feasible cell is
`lb=6, J=7`: 3,377 Toffolis per loader pass, or 6,754 total across the forward
and reverse passes, 789 over the 5,965 gate. The compact proxy screen is closed
as no-go. The result does not rule out a different fitted table with unusually
low plane ranks.

## Method and evidence

The target shape `(R,B,C)=(8,64,40)` implies 588 address rows: 76 one-body rows
plus `8*64` factor rows. Since no candidate fit exists, the screen maps the
tracked W82 word table into that geometry: keep rows 0–75, then take the first
64 rows from each of the first eight old 127-row factor groups. This produces a
`(588,75)` table, the same 75 Givens-angle columns and seven-bit words as W82.
Its NPZ and mapped-table hashes, the complete grid, and source hashes are in the
[evaluation receipt](../../evals/2026-12-31-exp355-loader-proxy.json).

The in-house ANF planner (`dfthcsos_gen.anf.anf_toffolis`) prices each padded
`J`-word delta batch as `shared monomial ANDs + sum(ceil(centered_rank/2))` over
its bit planes. The unary proxy uses `dfthcsos_gen.loader.unary_toffolis`.
These are one-pass counts; the angle total charges two passes. No circuit was
generated, and the public ThemBones builder and official verifier were not run.

For the default `lb=5, J=8` cell, `H=19`, `L=32`, shared monomial ANDs are
`13+26=39`. Every plane has centered rank at most 18 and costs at most 9
Toffolis; 56 planes therefore cap at 543 per batch, 5,430 per pass, and 10,860
total. The mapped proxy reaches that bound. The unary proxy is 5,860 per pass,
11,720 total. Both totals exceed the 5,965 gate.

| lb | J=6 | J=7 | J=8 | J=9 | J=10 |
|---:|---:|---:|---:|---:|---:|
| 4 | 9,802 (94 q) | 9,526 (101 q) | 9,780 (108 q) | 9,810 (115 q) | 9,608 (122 q) |
| 5 | 10,842 (92 q) | 10,560 (99 q) | 10,860 (106 q) | 10,908 (113 q) | 10,644 (120 q) |
| 6 | 7,072 (115 q) | **6,754 (122 q)** | cap (129 q) | cap (136 q) | cap (143 q) |
| 7 | cap (174 q) | cap (181 q) | cap (188 q) | cap (195 q) | cap (202 q) |

Cells show total angle Toffolis across two passes; parenthetical values are
qubits. The smallest follow-up is a candidate-specific static plane-rank count
at most 2,982 per pass (total at most 5,964), using the actual compact fitted word
table. Until then, the bounded fit was not run because the loader gate failed
first. No official verification or submission was attempted.

## Reproduction

```powershell
Set-Location tmp/github_publish
& ..\..\.venv\Scripts\python.exe experiments\exp-355-compact-shape-screen\loader_proxy.py `
  ..\exp249\submission.zip `
  ..\research_2 `
  evals\2026-12-31-exp355-loader-proxy.json
```
