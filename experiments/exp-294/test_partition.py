"""Partition optimum versus exhaustive enumeration; rank scores versus dense bits."""
from types import SimpleNamespace
import numpy as np
from partition import best_partition,exact_blocks


def partitions(ids):
    if not ids:
        yield []
        return
    head,*tail=ids
    for parts in partitions(tail):
        yield [[head]]+[p.copy() for p in parts]
        for i,part in enumerate(parts):
            if len(part)<4:
                yield parts[:i]+[[head]+part]+parts[i+1:]


class Span:
    def __init__(self):self.basis={}
    def add(self,row):
        while row:
            i=row.bit_length()
            if i not in self.basis:self.basis[i]=row;return
            row^=self.basis[i]
    def __len__(self):return len(self.basis)


def dense_rank(matrix):
    matrix=matrix.copy();rank=0
    for column in range(matrix.shape[1]):
        candidates=np.flatnonzero(matrix[rank:,column])
        if not len(candidates):continue
        chosen=rank+int(candidates[0]);matrix[[rank,chosen]]=matrix[[chosen,rank]]
        for row in range(rank+1,len(matrix)):
            if matrix[row,column]:matrix[row]^=matrix[rank]
        rank+=1
        if rank==len(matrix):break
    return rank


rng=np.random.default_rng(294)
for _ in range(10):
    ids=list(range(6))
    costs={mask:int(rng.integers(1,30)) for mask in range(1,64) if mask.bit_count()<=4}
    blocks,score=best_partition(ids,costs)
    expected=min(sum(costs[sum(1<<i for i in b)] for b in p) for p in partitions(ids))
    assert score==expected and sorted(i for b in blocks for i in b)==ids
    x=rng.integers(0,64,size=(8,5),dtype=np.uint32)
    an=SimpleNamespace(nl=6,nr=8,X0=x,ymasks=[63])
    support=[int(np.bitwise_or.reduce(x[:,o])) for o in range(5)]
    details=[];selected=exact_blocks(an,support,5,Span,details)
    assert sorted(i for b in selected for i in b)==list(range(6))
    for row in details[0]['selected']:
        ts=row['coordinates']
        dense=np.concatenate([((x>>t)&1).astype(np.uint8) for t in ts],axis=1)
        assert row['row_rank']==dense_rank(dense)
    an.ymasks=[15,60]
    split=exact_blocks(an,support,5,Span)
    assert sorted(i for block in split for i in block)==list(range(6))
    for block in split:
        assert any(all(mask>>i&1 for i in block) for mask in an.ymasks)
print('PASS: 10 exhaustive partition optima and independent dense block ranks')
