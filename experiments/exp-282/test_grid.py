"""Independent dense checks for exact rank-two word-step error changes."""
from pathlib import Path
import sys
import numpy as np
from grid import exact_changes,packed_rows,factors


def main():
    rng=np.random.default_rng(282)
    for _ in range(60):
        p=9;c=4
        x=rng.normal(size=(p,c));w=rng.normal(size=c);d=rng.normal(size=p)
        residual=rng.normal(size=(p,p));residual=(residual+residual.T)/2
        b=x@w;gamma=w@w
        changed=residual+np.outer(b,d)+np.outer(d,b)+gamma*np.outer(d,d)
        direct=np.linalg.norm(changed)**2-np.linalg.norm(residual)**2
        formula=exact_changes(residual,b[:,None],d[:,None],np.array([gamma]))[0]
        np.testing.assert_allclose(formula,direct,atol=1e-9,rtol=1e-10)
    sys.path.insert(0,'tmp/competition_data_refresh/verifiers/dfthcsos')
    from scoreinfra.dfthc_math import reconstruct_u_vectors
    edges=np.array([[0,i] for i in range(1,8)])
    for _ in range(20):
        words=rng.integers(0,128,size=(6,7));weights=rng.normal(size=(2,3,2))
        vectors=reconstruct_u_vectors(words/64,edges);dictionary=packed_rows(vectors)
        x=factors(dictionary,weights);flat=x.transpose(1,0,2).reshape(36,-1)
        target=rng.normal(size=(36,36));target=(target+target.T)/2
        residual=flat@flat.T-target
        row,col=int(rng.integers(6)),int(rng.integers(7));g,i=divmod(row,3)
        changed=words.copy();changed[row,col]=(changed[row,col]+1)%128
        new=packed_rows(reconstruct_u_vectors(changed/64,edges))
        d=new[row]-dictionary[row];w=weights[g,i];b=x[g]@w
        formula=exact_changes(residual,b[:,None],d[:,None],np.array([w@w]))[0]
        direct_x=factors(new,weights).transpose(1,0,2).reshape(36,-1)
        direct=np.linalg.norm(direct_x@direct_x.T-target)**2-np.linalg.norm(residual)**2
        np.testing.assert_allclose(formula,direct,atol=2e-10,rtol=1e-9)
    print('PASS:60 dense update identities;20 official single-angle grid redecodes versus direct grouped tensors')


if __name__=='__main__':main()
