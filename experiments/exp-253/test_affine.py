"""Compare live-wire affine solving with independent exhaustive XOR enumeration."""
import numpy as np
import sys
from substitute import affine_solution,transform


def check():
    rng = np.random.default_rng(253)
    for trial in range(100):
        full = 255
        wires = rng.integers(0,256,size=6).tolist()
        target = trial%6
        value = int(rng.integers(0,256))
        sources = [w for i,w in enumerate(wires) if i!=target]+[full]
        reachable = {0}
        for v in sources: reachable |= {v^u for u in reachable}
        found = affine_solution(wires,value,target,full)
        assert (found is not None)==(value in reachable)
        if found is not None:
            result = full if (found>>len(wires))&1 else 0
            assert not (found>>target)&1
            for i,w in enumerate(wires):
                if (found>>i)&1: result ^= w
            assert result==value
    # A target-only dependency must not be admitted as its own control.
    assert affine_solution([0,85],85,1,255) is None
    assert affine_solution([0,85],0,1,255)==0
    print('PASS: 100 exhaustive affine-span comparisons, target exclusion and zero')


def check_transform(kit):
    sys.path.insert(0,kit)
    import replay
    domain = replay.Domain(nv=8,J=1,brot=1)
    batches = replay.table_batches(np.zeros((8,1),dtype=int),domain)
    text = '\n'.join(['CCX q0 q1 q12','CX q12 q13','CCX q0 q1 q14',
                      'CX q14 q13','HMR q14 b0','CZ q0 q1 if b0',
                      'HMR q12 b1','CZ q0 q1 if b1'])+'\n'
    assert replay.check_ops(replay._ops_from_text(text),batches,0,domain)[0]
    updated,record = transform(text,0,batches,domain,replay)
    assert record['tested']==2 and len(record['substitutions'])==1
    assert 'CX q12 q14' in updated and 'CCX q0 q1 q14' not in updated
    assert replay.check_ops(replay._ops_from_text(updated),batches,0,domain)[0]
    # The phase checker must reject an otherwise correct data-path rewrite.
    broken = updated.replace('CZ q0 q1 if b0','')
    assert not replay.check_ops(replay._ops_from_text(broken),batches,0,domain)[0]
    print('PASS: synthetic CCX replacement, both passes, scratch and phase rejection')


if __name__=='__main__':
    check()
    if len(sys.argv)>1: check_transform(sys.argv[1])
