"""Verify pair templates, transport and CSWAP expansion on full small spaces."""
import sys
from pathlib import Path
import numpy as np
from merge import optimize,one_pass
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'exp-254'))
from test_cancel import apply


def equivalent(before,after):
    for value in range(64):
        state=[value>>i&1 for i in range(6)]
        assert apply(before,state)==apply(after,state)


def check():
    examples = ['CCX q0 q1 q2\nCCX q1 q0 q3',
                'CCX q0 q1 q3\nCCX q0 q2 q3',
                'CCZ q0 q1 q2\nCCZ q1 q0 q3',
                'CCX q0 q1 q2\nCX q2 q4\nCCX q0 q1 q3']
    for text in examples:
        result,record=one_pass(text)
        assert sum(record.values())==1
        equivalent(text,result)
    blocked='CCX q0 q1 q2\nCX q3 q4\nCCX q0 q1 q3'
    assert not one_pass(blocked)[1]
    rng=np.random.default_rng(255)
    for _ in range(30):
        lines=[]
        for _ in range(30):
            name=('CX','CCX','CCZ','CSWAP')[int(rng.integers(4))]
            w=rng.choice(6,2 if name=='CX' else 3,replace=False)
            lines.append(name+' '+' '.join(f'q{q}' for q in w))
        text='\n'.join(lines)
        for expand in (False,True): equivalent(text,optimize(text,expand)[0])
    print('PASS: templates, backward transport/barrier, 60 random rewrites x64 states with exact phases')


if __name__=='__main__': check()
