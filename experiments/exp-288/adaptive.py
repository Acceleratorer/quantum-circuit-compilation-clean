"""Real adaptive exact selection among sampled Chemistry word proposals."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).parents[1]/'exp-285'))
from ranking import priorities


def select_bounds(lower,exact_for_indices,batch_size=32,guard=1e-11):
    lower=np.asarray(lower,dtype=float)
    assert lower.ndim==1 and len(lower)>0 and np.all(np.isfinite(lower))
    guarded=lower-guard;order=np.argsort(guarded,kind='stable')
    queried=[];values=[];cursor=0;best=np.inf;batches=0
    while cursor<len(order):
        if cursor and guarded[order[cursor]]>=best:break
        ids=order[cursor:cursor+batch_size]
        exact=np.asarray(exact_for_indices(ids),dtype=float)
        assert exact.shape==ids.shape and np.all(np.isfinite(exact))
        assert np.all(exact>=guarded[ids]),'Observed exact value violates guarded lower bound'
        queried.extend(map(int,ids));values.extend(map(float,exact))
        best=min(best,float(exact.min()));cursor+=len(ids);batches+=1
    remaining=float(guarded[order[cursor]]) if cursor<len(order) else None
    assert remaining is None or remaining>=best
    metadata=dict(mode='adaptive_guarded_lower_bound',batch_size=batch_size,numerical_guard=guard,
                  proposed_moves=len(lower),exact_queries=len(queried),batches=batches,
                  best_queried_exact=best,min_remaining_guarded_lower=remaining,
                  all_proposals_queried=cursor==len(order),certified_sampled_best=True,
                  certificate_scope='Numerical guarded bounds; best among sampled proposals only, not the full grid')
    return np.array(queried,dtype=int),np.array(values),metadata


def adaptive_selector(residual,b,d,gamma,res_b,exact_for_indices):
    _,_,lower,_=priorities(residual,b,d,gamma,res_b)
    return select_bounds(lower,exact_for_indices)
