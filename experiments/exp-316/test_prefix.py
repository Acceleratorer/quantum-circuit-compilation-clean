"""A continuation must match exact ordered cases and numerical source identity."""
from copy import deepcopy
from parity_fit import CIRCUIT_SHA, checked_prefix

pairs = [(0, 1), (0, 2)]
prior = dict(status='budget_complete', source_sha256=CIRCUIT_SHA,
    feature_sha256='fixture', input_count=3133452, pair_order_seed=316,
    planned_pairs=2, baseline_margin_turns=1., trials=[
        dict(name='xor0_1_control', parity_bits=[0, 1], dropped_rotation_indices=[]),
        dict(name='xor0_1_drop30', parity_bits=[0, 1], dropped_rotation_indices=[30]),
        dict(name='xor0_2_control', parity_bits=[0, 2], dropped_rotation_indices=[])])
assert len(checked_prefix(prior, 'fixture', pairs, 1.)) == 3  # Partial pairs are valid.
for kind in ('order', 'source', 'features', 'candidate'):
    bad = deepcopy(prior)
    if kind == 'order': bad['trials'][0], bad['trials'][1] = bad['trials'][1], bad['trials'][0]
    elif kind == 'source': bad['source_sha256'] = 'wrong'
    elif kind == 'features': bad['feature_sha256'] = 'wrong'
    else: bad['trials'][0]['candidate_file'] = 'unreviewed.kmb'
    try: checked_prefix(bad, 'fixture', pairs, 1.)
    except AssertionError: pass
    else: raise AssertionError(f'Accepted invalid continuation: {kind}')
print('PASS: ordered partial-pair continuation; rejected reordered cases, wrong source/features and unreviewed candidates')
