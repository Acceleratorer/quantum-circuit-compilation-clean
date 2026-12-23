"""Check bounded assignment costs and physical residue-preserving maps."""
import numpy as np
from scipy.optimize import linear_sum_assignment
from assignment import capacities, assignment_costs, make_mapping


def main():
    gains = np.random.default_rng(268).uniform(0, 1, 1143)
    permutation, costs, duplicates, penalty = assignment_costs(gains)
    assert sorted(permutation) == list(range(9))
    old, new = capacities(127), capacities(126)
    rows, cols = linear_sum_assignment(duplicates)
    assert duplicates[rows, cols].sum() == 3
    assert duplicates[permutation, np.arange(9)].sum() == 3
    assert penalty > 9 * np.abs(costs).max()
    selected = []
    direct_cost = 0.
    for target, source in enumerate(permutation):
        for residue in range(16):
            candidates = [127 * source + b for b in range(127)
                          if (76 + 127 * source + b) % 16 == residue]
            count = min(len(candidates), new[target, residue])
            order = sorted(candidates, key=lambda i: gains[i], reverse=True)
            selected.extend(order[:count])
            direct_cost += sum(gains[i] for i in order[count:])
    np.testing.assert_allclose(direct_cost, costs[permutation, np.arange(9)].sum())
    assert len(selected) == 1131  # 1143 original leaves minus12 unique deletions.
    mapping = make_mapping(selected, permutation, np.ones((9, 127, 45)))
    assert len(np.unique(mapping)) == 1131 and mapping.size == 1134
    assert set(mapping.ravel()) == set(selected)
    print('PASS: minimum3 duplicates; additive deletion cost;12 unique removals; group/residue mapping')


if __name__ == '__main__': main()
