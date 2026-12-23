"""Check commuting cancellation on exhaustive small reversible basis states."""
import numpy as np
from fractions import Fraction
from cancel import cancel


def apply(text,state):
    q = list(state)
    phase = Fraction(0)
    for line in text.splitlines():
        name,*raw = line.split()
        w = [int(t[1:]) for t in raw if t.startswith('q')]
        if name=='X': q[w[0]] ^= 1
        elif name=='CX': q[w[1]] ^= q[w[0]]
        elif name=='CCX': q[w[2]] ^= q[w[0]]&q[w[1]]
        elif name=='SWAP': q[w[0]],q[w[1]] = q[w[1]],q[w[0]]
        elif name=='CSWAP' and q[w[0]]: q[w[1]],q[w[2]] = q[w[2]],q[w[1]]
        elif name in ('Z','CZ','CCZ'): phase += int(all(q[i] for i in w))
        elif name=='Z_POW': phase += Fraction(raw[-1])*q[w[0]]
        else: assert name=='CSWAP'
    return q,phase%2


def check():
    assert cancel('CCX q0 q1 q2\nX q3\nCCX q1 q0 q2')[1]=={'CCX':2}
    assert cancel('CCX q0 q1 q2\nCX q2 q3\nCCX q0 q1 q2')[1]=={}
    for barrier in ('HMR q4 b0','Z q4 if b0','PUSH_CONDITION if b0','POP_CONDITION'):
        assert cancel('X q0\n'+barrier+'\nX q0')[1]=={}
    assert cancel('PUSH_CONDITION if b0\nX q0\nX q0\nPOP_CONDITION')[1]=={'X':2}
    assert cancel('CX q0 q1\nZ q1\nCX q0 q1')[1]=={}
    assert cancel('CCX q0 q1 q2\nCZ q0 q1\nCCX q0 q1 q2')[1]=={'CCX':2}
    rng = np.random.default_rng(254)
    names = ('X','CX','CCX','SWAP','CSWAP','Z','CZ','CCZ','Z_POW')
    for _ in range(40):
        lines=[]
        for _ in range(40):
            name=names[int(rng.integers(0,len(names)))]
            size={'X':1,'CX':2,'CCX':3,'SWAP':2,'CSWAP':3,'Z':1,'CZ':2,'CCZ':3,'Z_POW':1}[name]
            wires=rng.choice(5,size,replace=False)
            lines.append(name+' '+ ' '.join(f'q{q}' for q in wires)+(' 0.125' if name=='Z_POW' else ''))
        text='\n'.join(lines)
        updated,_=cancel(text)
        for value in range(32):
            state=[value>>i&1 for i in range(5)]
            assert apply(text,state)==apply(updated,state)
    print('PASS: 40 random5-qubit circuits x32 states with exact phases; control/barrier cases')


if __name__=='__main__': check()
