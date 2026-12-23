"""Canonicalize the Chemistry compiler's mixed-output basis, preserving its map."""
import numpy as np


def canonicalize(an):
    old=an.X0.copy();old_g=list(an.G)
    positions=sorted(range(an.nl),key=lambda t:(an.level[t],t))
    def packed(column):
        value=0
        for pos,t in enumerate(positions):
            bits=sum(int((x>>np.uint32(t))&1)<<m for m,x in enumerate(column))
            value|=bits<<(pos*an.nr)
        return value
    columns=[packed(old[:,o]) for o in range(old.shape[1])]
    pivots=[v.bit_length()-1 for v in columns]
    assert all(p>=0 for p in pivots) and len(set(pivots))==len(pivots)
    operations=[]
    for j in sorted(range(len(columns)),key=lambda j:pivots[j]):
        for i in range(len(columns)):
            if i!=j and columns[i]>>pivots[j]&1:
                assert pivots[i]>pivots[j]
                columns[i]^=columns[j]
                an.X0[:,i]^=an.X0[:,j]
                an.G=[g^(1<<j) if g>>i&1 else g for g in an.G]
                operations.append([i,j])
    for i,value in enumerate(columns):
        assert value.bit_length()-1==pivots[i]
        assert all(not(value>>p&1) for j,p in enumerate(pivots) if i!=j)
        assert value==packed(an.X0[:,i])
    def reconstruct(matrix,mapping):
        result=np.zeros((matrix.shape[0],len(mapping)),dtype=np.uint32)
        for q,g in enumerate(mapping):
            for o in range(matrix.shape[1]):
                if g>>o&1:result[:,q]^=matrix[:,o]
        return result
    np.testing.assert_array_equal(reconstruct(old,old_g),reconstruct(an.X0,an.G))
    return dict(column_xors=operations,basis_functions=len(columns),output_map_exact=True,
                nonzero_cells_before=int(np.count_nonzero(old)),nonzero_cells_after=int(np.count_nonzero(an.X0)))
