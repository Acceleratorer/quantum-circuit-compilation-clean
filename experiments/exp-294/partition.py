"""Exact small-block partition score for Chemistry lookup synthesis."""
from functools import lru_cache
from itertools import combinations

import numpy as np


def best_partition(ids,costs,max_block=4):
    ids=tuple(sorted(ids))
    full=sum(1<<i for i in ids)
    @lru_cache(None)
    def solve(mask):
        if not mask:return 0,()
        first=(mask&-mask).bit_length()-1
        rest=[i for i in ids if i!=first and mask>>i&1]
        best=None
        for size in range(min(max_block-1,len(rest))+1):
            for extra in combinations(rest,size):
                block=(1<<first)|sum(1<<i for i in extra)
                score,tail=solve(mask^block)
                parts=(block,)+tail
                key=(costs[block]+score,len(parts),parts)
                if best is None or key<best:best=key
        return best[0],best[2]
    score,blocks=solve(full)
    return [[i for i in ids if block>>i&1] for block in blocks],score


def exact_blocks(an,support,outputs,span_type,details=None):
    counts=[sum(bool(s>>t&1) for s in support) for t in range(an.nl)]
    classes={}
    for t,count in enumerate(counts):
        if count:
            phase_signature=tuple(bool(p>>t&1) for p in an.ymasks)
            classes.setdefault(phase_signature,[]).append(t)
    # Empty output-coordinate cells are left as zero columns. This preserves
    # the row rank while permitting cheap concatenation of output bit masks.
    planes={}
    for t in range(an.nl):
        bits=(an.X0>>np.uint32(t))&1
        planes[t]=[sum(int(value)<<o for o,value in enumerate(row)) for row in bits]
    result=[]
    for signature,ids in classes.items():
        costs={};block_info={}
        for size in range(1,min(4,len(ids))+1):
            for group in combinations(ids,size):
                rows=[sum(planes[t][m]<<(outputs*j) for j,t in enumerate(group)) for m in range(an.nr)]
                span=span_type()
                for row in rows:span.add(row)
                ambient=sum(counts[t] for t in group)
                rank=len(span)
                codimension=min(ambient-rank,min(counts[t] for t in group)//2)
                mask=sum(1<<t for t in group)
                costs[mask]=ambient-codimension
                block_info[mask]=dict(coordinates=list(group),ambient=ambient,row_rank=rank,
                                      default_codimension=codimension,feature_score=costs[mask])
        blocks,score=best_partition(ids,costs)
        result.extend(blocks)
        if details is not None:
            details.append(dict(phase_signature=list(signature),coordinates=ids,
                                candidate_blocks=len(costs),minimum_feature_score=score,
                                selected=[block_info[sum(1<<t for t in block)] for block in blocks]))
    return result
