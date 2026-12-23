"""Exhaustive small-coordinate tests using direct scalar gates and inverses."""
from data_isometry import audit, classify, inverse, matvec, parity


def check():
    rows = [0b101,0b010,0b100]
    inv = inverse(rows)
    assert inv is not None
    for x in range(8):
        assert matvec(inv,matvec(rows,x)) == x
    assert inverse([1,1]) is None
    for dependent in (0,1,2,3,4,5,6,7):
        # Four physical wires, target q3 affine in three free input bits.
        dep = (1<<4) | (dependent << 1)
        for const in (0,1):
            region = ['CCX q0 q1 q3','X q2','CX q3 q2','HMR q3 b0']
            result = audit(region,0,3,dep|const,nq=4)
            expected_rows = [1,2,4 ^ dependent]
            expected = classify(expected_rows,4,1,2)
            assert result['status'] == expected['status']
            outputs = []
            for x in range(8):
                q = [(x>>j)&1 for j in range(3)]
                q.append(parity(x & dependent)^const)
                q[3] ^= q[0] & q[1]
                q[2] ^= 1
                q[2] ^= q[3]
                y = sum(q[j]<<j for j in range(3))
                symbolic = matvec(expected_rows,x) ^ ((1^const)<<2) ^ (((x&1)&((x>>1)&1))<<2)
                assert y == symbolic
                outputs.append(y)
                if result['status'] == 'generic_data_isometry':
                    z = matvec(inverse(expected_rows), y ^ ((1^const)<<2))
                    restored = z ^ (result['v'] if (z&1) and ((z>>1)&1) else 0)
                    assert restored == x
            if result['status']=='generic_data_isometry':
                assert len(set(outputs))==8
    fail = ['CCX q0 q1 q3','CX q3 q0','HMR q3 b0']
    assert audit(fail,0,2,1<<4,nq=4)['status']=='control_changes_along_v'
    assert len({(x ^ (((x&1)&((x>>1)&1)))) for x in range(8)}) < 8
    singular = ['CCX q0 q1 q3','HMR q2 b0']
    assert audit(singular,0,1,1<<4,nq=4)['status']=='M_singular'
    guarded = ['CCX q0 q1 q3','X q2 if b0','HMR q3 b0']
    assert audit(guarded,0,2,1<<4,nq=4)['reason']=='conditional_data'
    print('PASS: exact matrix inverse, exhaustive scalar maps/inverses over small boundaries, singular/control-shift failures, conditional exclusion')


if __name__ == '__main__':
    check()
