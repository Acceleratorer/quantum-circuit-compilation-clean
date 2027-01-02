# Exp-447 · grouped DQI products

This experiment follows the joint-difference lead left open by [Exp-446](../exp-446-dqi-width/README.md). It pins the public V7 DQI member by SHA-256 through the shared reader, searches for repeated products with aligned reverse output directions, and exactly checks the four largest aligned groups.

## Screen

The two fingerprint seeds agree on 310,395 active CCX sites, 3,018 repeated product planes of size two, 210 planes of size three, and 168 shared-factor contacts. Those contacts form four aligned groups of 42 product sites:

| First group | Second group | Instruction span |
| ---: | ---: | ---: |
| 1,815–1,856 | 1,983–2,024 | 111,902,061–111,906,847 |
| 1,857–1,898 | 1,941–1,982 | 111,903,081–111,905,922 |
| 314,367–314,408 | 314,535–314,576 | 161,155,033–161,159,819 |
| 314,409–314,450 | 314,493–314,534 | 161,156,053–161,158,894 |

Each paired group has an exactly identical ordered sequence of 42 CCX operand tuples, but the surrounding CNOT schedules differ. The 168 contacts are leads from a 64-bit Boolean fingerprint with affine constants omitted; they do not establish equivalent controls or a valid rewrite.

## Exact local check

`exact_boolean.py` models each touched wire as an algebraic normal form over independent Boolean inputs at the start of its window. The local windows contain only unconditional CX and CCX gates, so equality of these polynomials proves equality for every computational-basis input and introduces no phase ambiguity. The largest checked window touches 84 wires; the largest intermediate polynomial has 14,886 terms.

None of the four complete windows is an identity. For each pair, the full 900-gate (or 904-gate) first span differs from the paired second span, is not an involution, and does not commute with the intervening gates. The repeated CCX tuples alone therefore do not justify deleting or merging these windows. No candidate circuit or submission was produced.

This is a local rejection only. It is not a lower bound for the full DQI circuit, and it does not test every possible algebraic resynthesis of the windows. Even a rewrite saving all 168 contacts would affect only about 0.05% of the pinned circuit's 317,939 static Toffoli-like sites, far below the current DQI-only tie target.

## Current leaderboard

The 2027-01-02 07:32 UTC Kaggle CLI snapshot retains Entangled Team at 38.59177. AnhBaChaCu is at 34.03634, rank 1,056 of 6,258 ranked teams. See the compact [leaderboard receipt](../../evals/2027-01-02-live-leaderboard-073208Z.json).

## Reproduce

Run these commands from the Git root with the pinned KMB member available at the path below. `groups.py` and `clusters.py` use NumPy and Numba; the local Python 3.12 environment can be created ephemerally with `uv`.

```powershell
$member = '../exp426-atakan-20270101T0504Z/dqi.kmb'
uv run --python 3.12 --with numpy --with numba python -B experiments/exp-447-product-groups/groups.py $member
uv run --python 3.12 --with numpy --with numba python -B experiments/exp-447-product-groups/clusters.py $member
uv run --python 3.12 --with numpy --with numba python -B experiments/exp-447-product-groups/exact_boolean.py $member
```

`inspect_clusters.py` prints the decoded CCX operand groups. `refresh_leaderboard.py` reads a Kaggle CLI leaderboard ZIP in memory and writes a receipt without extracting Kaggle's timestamped member name to disk.
