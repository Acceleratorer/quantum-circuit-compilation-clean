"""Compare dual bounds to direct finite grouped least-squares projections."""
import numpy as np
from dual import witnesses


def main():
    rng=np.random.default_rng(271)
    for _ in range(30):
        e=rng.normal(size=(8,5)); groups=np.array([0,0,1,1,2])
        target=rng.normal(size=(8,8));target=(target+target.T)/2
        q,r=np.linalg.qr(e,mode='reduced');a=q.T@target@q
        outside2=float(np.linalg.norm(target-q@a@q.T)**2)
        record,_,_=witnesses(r,a,groups,outside2)
        features=[]
        for i in range(5):
            for j in range(i,5):
                if groups[i]==groups[j]:
                    features.append(((np.outer(e[:,i],e[:,j])+np.outer(e[:,j],e[:,i]))/2).ravel())
        design=np.array(features).T
        coef=np.linalg.lstsq(design,target.ravel(),rcond=None)[0]
        exact=float(np.linalg.norm(target.ravel()-design@coef))
        assert record['max_pair']['lower_bound_Ha']<=exact+1e-9
        assert record['aggregate']['lower_bound_Ha']<=exact+1e-9
        assert record['identity_max_abs']<1e-12
        assert record['aggregate']['transformed_within_group_max_abs']<1e-10
    print('PASS:30 grouped least-squares comparisons; pair identities; aggregate orthogonality')


if __name__=='__main__':main()
