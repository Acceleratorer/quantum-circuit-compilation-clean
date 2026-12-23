"""Check conservative affine transport and exclusions on independent fixtures."""
from scan import scan


def check():
    good='\n'.join(['CCX q0 q1 q22','CX q2 q0','CX q22 q3','HMR q22 b0',
                    'CZ q0 q1 if b0','CZ q2 q1 if b0'])
    row=scan(good)['candidates'][0]
    assert row['fanouts']==1 and row['transported_A']==(1<<0)^(1<<2)
    assert row['transported_B']==1<<1
    for inserted in ('CCX q2 q3 q0','HMR q0 b9','PUSH_CONDITION if b9'):
        bad=good.replace('CX q2 q0',inserted)
        assert scan(bad)['candidate_count']==0
    shared=good+'\nBIT_INVERT b1 if b0'
    assert scan(shared)['candidate_count']==0
    target=good.replace('CX q22 q3','CX q22 q0')
    assert scan(target)['candidate_count']==0
    print('PASS: affine-control transport, nonlinear/reset/guard/shared-measurement exclusions')


if __name__=='__main__':check()
