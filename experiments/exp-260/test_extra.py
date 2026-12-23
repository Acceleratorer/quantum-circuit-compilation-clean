"""Check added input/global phases independently across the complete small domain."""
from pathlib import Path
import sys
import numpy as np
import kickmix as km
from fit_inputs import extra_phase
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'exp-257'))
from features import trace


def check():
    xs=np.array([0,1],dtype=np.uint64)
    for kind in ('constant',0):
        for sign in (1,-1):
            text=extra_phase('',kind,sign/16)
            result=trace(text,xs,width=1,nq=23)
            value=(sign*(1<<60))% (1<<64)
            expected=np.array([value,value] if kind=='constant' else [0,value],dtype=np.uint64)
            np.testing.assert_array_equal(result['phase'],expected)
    assert extra_phase('X q0\n',0,0.)=='X q0\n'
    t=km.Circuit(extra_phase('',0,1/8)).operation_statistics()
    r=km.Circuit(extra_phase('',0,1/16)).operation_statistics()
    assert int(t.num_t_like)==1 and int(t.num_z_pow(min_clifford_hierarchy_level=4))==0
    assert int(r.num_z_pow(min_clifford_hierarchy_level=4))==1
    print('PASS: positive/negative global and input phases, restored scratch, zero and T/rotation classification')


if __name__=='__main__':check()
