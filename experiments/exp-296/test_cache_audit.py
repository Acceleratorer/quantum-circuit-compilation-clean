"""Independent table-function categories, including the partial final bank."""
import numpy as np
from cache_audit import classify

n=19;address=np.arange(n)
def packed(first,second=None):
    if second is None:second=first
    return int.from_bytes(np.packbits(np.r_[first,second],bitorder='little').tobytes(),'little')
low=(address%4)==1;high=(address//4)%2==1
assert classify(packed(low),n,2)=='low_only'
assert classify(packed(high),n,2)=='high_only'
assert classify(packed(low^high),n,2)=='mixed'
assert classify(packed(low,~low),n,2)=='pass_dependent'
assert classify(packed(np.ones(n,dtype=bool)),n,2)=='low_only'
assert classify(packed(np.zeros(n,dtype=bool)),n,2)=='low_only'
print('PASS: low/high/mixed/pass-dependent/constants on a partial-bank domain')
