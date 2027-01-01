---
id: exp-429
title: shared branch output tag minimum
task: dqi
status: stop-minimum-two-bits
date: 2027-01-01
result: STOP_MINIMUM_TWO_TAG_BITS
---

# Exp-429 — shared decoded-output tag minimum

## Question

Can one tag bit preserve branch identity across p0, p1, p2, and the combined
p3/p4 decoder outputs, or does the corpus require a wider shared ABI?

## Measured output collisions

The audit loads the four existing Q=78 KMBs and simulates each on the 768-row
Exp-407 corpus. Their target counts are 14 p0, 37 p1, 648 p2, and 6 p3/p4.
The 705 target rows have 678 unique output states; the within-class duplicate
groups correspond to duplicate BM states in the source corpus.

| Output classes | Shared states |
| --- | ---: |
| p0 / p1 | 0 |
| p0 / p2 | 6 |
| p0 / p3/p4 | 0 |
| p1 / p2 | 18 |
| p1 / p3/p4 | 0 |
| p2 / p3/p4 | 0 |

A one-bit p2-versus-other coloring separates these cross-class collision
edges. That bit alone does not stop later KMBs from mutating earlier decoded
outputs. In all six ordered pairs in the intended p0 → p1 → p2 → p3/p4 order,
the second KMB changes every target row produced by the first:

| Pair | Earlier target rows changed | Phase delta on earlier targets |
| --- | ---: | ---: |
| p0 → p1 | 14/14 | 0 |
| p0 → p2 | 14/14 | 1 |
| p0 → p3/p4 | 14/14 | 0 |
| p1 → p2 | 37/37 | 0 |
| p1 → p3/p4 | 37/37 | 0 |
| p2 → p3/p4 | 648/648 | 0 |

## Minimum shared invariants

The corpus requires two independent tag bits for the proposed ABI:

1. **Decoded guard:** set on all p0, p1, p2, and p3/p4 outputs so a later
   branch KMB can recognize and skip completed outputs.
2. **p2 discriminator:** set only on p2 outputs. The p0/p2 and p1/p2 output
   collisions require p2 to differ from both prefix-output classes.

One bit cannot carry both invariants. A common decoded guard leaves the 24
p2 cross-class collisions unresolved; a p2-versus-other discriminator does
not mark every completed output for later KMBs. The p0, p1, and p3/p4 output
sets are mutually disjoint, so this corpus does not require a third class bit.

All 30 added wires (global wires 48–77) are zero across the decoded target
outputs. Global wire 72 (`added[24]`) and wire 74 (`added[26]`) are candidate
locations for the decoded guard and p2 discriminator. Both also appear in
p2's residual cleanup predicate. The output states do not collide with raw
BM inputs after either candidate wire is omitted, but p2 outputs collide with
p0/p1 outputs even when examining the full 78-wire value. The p2 discriminator
therefore has to be retained while the p2 selector is still live; it cannot be
recovered from a collided output after cleanup.

The Exp-428 p0 dense-row phase flip on HMR wire 33 is a separate constraint.
Two tag bits alone do not make that composition phase-zero; a future prototype
must also address HMR scratch cleanliness.

## Reproduce

From `tmp/github_publish`:

```powershell
& '..\..\.venv\Scripts\python.exe' experiments\exp-429-shared-output-tag-minimum\collision_audit.py
```

The script verifies the pinned KMB hashes and writes [`result.json`](result.json).
This audit stops at the two-bit lower bound. It does not build a tag setter,
modify a decoder, submit to Kaggle, or test arbitrary states or superpositions.
