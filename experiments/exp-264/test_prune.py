"""Check rank-one projection gains and residue-aligned duplicate mapping."""
import numpy as np
from prune import deletion_gains,remove_direction,select,mapping_for
from scipy.linalg import solve_triangular


def check():
    rng=np.random.default_rng(264)
    for _ in range(10):
        d=rng.normal(size=(9,6));target=rng.normal(size=(9,9));target=(target+target.T)/2
        q,r=np.linalg.qr(d,mode='reduced');a=q.T@target@q
        outside=np.linalg.norm(target-q@a@q.T)**2
        y=solve_triangular(r.T,np.eye(6),lower=True);z=a@y
        for index,gain in enumerate(deletion_gains(y,z)):
            basis=np.linalg.qr(np.delete(d,index,axis=1),mode='reduced')[0]
            direct=np.linalg.norm(target-basis@(basis.T@target@basis)@basis.T)**2
            np.testing.assert_allclose(outside+gain,direct,atol=1e-10)
        chosen,record=select(r,a,outside,np.repeat([0,1],3),np.array([2,1]))
        assert len(chosen)==3 and record['removed_count']==3
    weights=np.ones((9,127,45));selected=[];bases=126
    for g in range(9):
        for residue in range(16):
            old=[127*g+b for b in range(127) if (76+127*g+b)%16==residue]
            need=sum((76+g*bases+b)%16==residue for b in range(bases))
            selected+=old[:min(need,len(old))]
    mapping=mapping_for(selected,bases,weights)
    assert mapping.shape==(9,126) and len(np.unique(mapping))==len(selected)
    print('PASS:60 direct deletion comparisons,10 sequential projections, residue alignment and duplicates')


if __name__=='__main__':check()
