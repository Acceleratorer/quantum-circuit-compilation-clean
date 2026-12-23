"""Independent scalar gate actions plus post-active observer guard coverage."""
import itertools
import numpy as np
from identity_audit import action, screen


def check():
    for a, b, c in itertools.product((0, 1), repeat=3):
        q = (a, b, c)
        assert action('CCX', (0, 1, 2), q) == int(a == b == 1)
        assert action('CCZ', (0, 1, 2), q) == int(a == b == c == 1)
        assert action('CSWAP', (0, 1, 2), q) == int(a == 1 and b != c)
        # CCX controls, CCZ data, and CSWAP control/target XOR survive application.
        for op, after in [('CCX', (a,b,c ^ (a & b))), ('CCZ', q),
                          ('CSWAP', (a,c,b) if a else q)]:
            assert action(op, (0,1,2), after) == action(op, (0,1,2), q)
    text = '\n'.join([
        'CCX q0 q1 q22', 'CCX q0 q1 q22',
        'CCX q23 q0 q22', 'CCZ q23 q0 q1', 'CSWAP q23 q0 q1',
        'CSWAP q0 q1 q2', 'CSWAP q0 q1 q2',
        'HMR q22 b0', 'PUSH_CONDITION if b0', 'CCZ q23 q0 q1',
        'POP_CONDITION', 'BIT_INVERT b0', 'PUSH_CONDITION if b0',
        'CCZ q23 q0 q1 if b0', 'CCZ q23 q0 q1 if b1', 'POP_CONDITION'])
    result = screen(text, np.arange(1,9,dtype=np.uint64))
    assert result['identity_when_active_lines_1based'] == [3,4,5,10,14]
    assert result['never_active_lines_1based'] == [15]
    assert 10 not in result['patterns'][0]['identity_when_active_lines_1based']
    assert 10 in result['patterns'][1]['identity_when_active_lines_1based']
    assert 14 in result['patterns'][0]['identity_when_active_lines_1based']
    assert 14 not in result['patterns'][1]['identity_when_active_lines_1based']
    print('PASS: exhaustive scalar actions, post-op invariance, active guards, inherited/direct conditions, never-active separation')


if __name__ == '__main__':
    check()
