# Exp-268: Chemistry B126 group-assignment screen

One bounded assignment screen passes the necessary numerical span gate:
**19.4401551641 mHa**, independently recomputed by QR. This does not establish
a feasible grouped factorization or a valid candidate score.

Source: exp-258 Chemistry NPZ, SHA-256
`06e259ba9cfda30b26905149977e8ab8e0bf294247a00de488081d7c73e69e30`.
The original source span floor is 12.3806457738 mHa. The prior exp-264 B126
fixed-group-order screen had a 26.2917430 mHa floor.

For each of the81 source/target group assignments, the screen sums the
smallest initial exact deletion gains needed by each of16 address residues.
Hungarian assignment first minimizes duplicate slots and then this additive
initial cost. The resulting target-slot-to-source-group permutation is
`[0,3,4,7,8,6,2,5,1]`. It needs **3 duplicate slots**, retaining1,131 unique
leaves and deleting12. The duplicate minimum is3, better than the proposed
four-duplicate hypothesis. The assignment is optimized for initial additive
gains, not for the final nonlinear sequence of projection updates.

The selected permutation receives one exact greedy screen reusing exp-264's
projection gains and rank-one removal updates. The independently recomputed
final QR floor is `0.01944015516405124` Ha, versus accumulated prediction
`0.01944015516405137` Ha. Assignment/setup took38.17 seconds; exact greedy
selection and independent QR took1.77 seconds; total39.99 seconds. No extra
permutation trials, W fitting or loader compilation ran.

The mapping preserves
`(76+source_leaf_id)%16 == target_global_row_address%16` and every target
group draws only from its assigned source group. Permuting complete source
groups is an exact source symmetry; subsequent pruning is certified only
by this numerical necessary gate. It is not a grouped PSD/rank feasibility
certificate and does not establish compiler relations beyond the residue
contract.

Artifacts are `tmp/exp268/summary.json` and
`tmp/exp268/b126_mapping.npz`. The NPZ contains only mapping, selected leaf IDs
and source-group permutation; it is not a valid submission file.

```
.venv/Scripts/python.exe tmp/github_publish/experiments/exp-268/test_assignment.py
$env:OPENBLAS_NUM_THREADS='2'
.venv/Scripts/python.exe -u tmp/github_publish/experiments/exp-268/assignment.py
```

The runner requires a fresh output summary. Tests verify the minimum duplicate
assignment, additive cost against direct selection, unique deletion count,
source-group ownership and global low-four-bit address alignment. Projection
updates and independent final QR are reused unchanged from exp-264.
