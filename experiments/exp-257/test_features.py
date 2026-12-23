"""Check exact fixed-branch arithmetic, phase and measurement fix-ups."""
from fractions import Fraction
import numpy as np
from features import trace,half_to_units


def check():
    xs=np.arange(8,dtype=np.uint64)
    text='\n'.join(['CCX q0 q1 q3','Z_POW q3 0.125','HMR q3 b0',
                    'CZ q0 q1 if b0','PUSH_CONDITION if b0','X q3','X q3','POP_CONDITION'])+'\n'
    reference=None
    for pattern in (0,1,257,258):
        row=trace(text,xs,width=3,nq=4,outcome=pattern)
        f=((xs&1)*((xs>>1)&1)).astype(np.uint8)
        np.testing.assert_array_equal(row['F'][:,0],f)
        np.testing.assert_array_equal(row['phase'],f.astype(np.uint64)*np.uint64(1<<60))
        if reference is None:reference=row['phase']
        else:np.testing.assert_array_equal(row['phase'],reference)
    for a in (Fraction(1,8),Fraction(-1,4),Fraction(3,2),Fraction(2),Fraction(1,2**80)):
        assert half_to_units(a)==round(a*2**63)%(1<<64)
    try:trace('X q3',xs,width=3,nq=4)
    except AssertionError:pass
    else:raise AssertionError('Dirty scratch accepted')
    print('PASS: exact features/phase, four HMR assignments, inherited guard, rounding and dirty-scratch rejection')


if __name__=='__main__':check()
