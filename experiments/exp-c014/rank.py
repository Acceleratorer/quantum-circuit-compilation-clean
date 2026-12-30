import numpy as np
from pairs import ops
from slack import Basis, pack
from sim import words, bits, batch, NA
W=words(); a=np.tile(np.arange(NA),2)
for k in range(15):
    res,full=ops(k,W)
    B=Basis(); B.add(full)
    for i in range(11): B.add(pack((a>>i)&1))
    st=np.vstack([bits(batch(W,k-1)),bits(batch(W,k))])
    for i in range(35): B.add(pack(st[:,i]))
    base=len(B.b); dep=sum(not B.add(x&y) for x,y in res)
    print(k,'inputs rank',base,'products',len(res),'dependent',dep,flush=True)
