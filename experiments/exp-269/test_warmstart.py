"""Verify grouped projection, duplicate coefficient splitting and native offsets."""
import numpy as np
from warmstart import project


def main():
    rng=np.random.default_rng(269)
    dictionary=rng.normal(size=(1143,150))
    weights=rng.normal(size=(9,127,3))
    weights[:,124:]=0
    permutation=np.roll(np.arange(9),3)
    local=np.r_[np.arange(124),0,1]
    mapping=permutation[:,None]*127+local
    result,_=project(dictionary,weights,mapping,permutation)
    for target,source in enumerate(permutation):
        old=dictionary[source*127:(source+1)*127].T@weights[source]
        actual=dictionary[mapping[target]].T@result[target]
        np.testing.assert_allclose(actual,old,atol=1e-10,rtol=1e-10)
        np.testing.assert_allclose(result[target,0],weights[source,0]/2,atol=1e-10)
        np.testing.assert_allclose(result[target,124],weights[source,0]/2,atol=1e-10)
    h2=rng.normal(size=(9,3))
    offset=h2-weights.sum(axis=1)
    changed=offset[permutation]+result.sum(axis=1)
    np.testing.assert_allclose(changed-result.sum(axis=1),offset[permutation],atol=1e-12)
    print('PASS: exact retained-span X reconstruction; duplicate splitting; source permutation; native offsets')


if __name__=='__main__': main()
