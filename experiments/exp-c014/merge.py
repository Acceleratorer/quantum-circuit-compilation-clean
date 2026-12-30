import numpy as np
from collections import defaultdict
from kmb import parse
from sim import words, bits, batch, NA
from slack import pack
def uses(k,W):
    h,meta,it=parse(f'base/dfthcsos/angle_k_{k}.kmb'); nq=h[2]
    a=np.tile(np.arange(NA),2); q=[0]*nq; s=[0]*nq   # s: product-coefficient mask per wire
    for i in range(11): q[i]=pack((a>>i)&1)
    st=np.vstack([bits(batch(W,k-1)),bits(batch(W,k))])
    for i in range(35): q[11+i]=pack(st[:,i])
    full=(1<<(2*NA))-1; ccx=[]; U=[]
    for op,w,b,c,ang in it:
        if c is not None:
            U.append(s[w[0]]); 
            if op==32: U.append(s[w[1]])
            continue
        if op==33: q[w[1]]^=q[w[0]]; s[w[1]]^=s[w[0]]
        elif op==34: q[w[0]],q[w[1]]=q[w[1]],q[w[0]]; s[w[0]],s[w[1]]=s[w[1]],s[w[0]]
        elif op==17: q[w[0]]^=full
        elif op==16: U.append(s[w[0]]); q[w[0]]=0; s[w[0]]=0
        elif op==49:
            U.append(s[w[0]]); U.append(s[w[1]])
            ccx.append((q[w[0]],q[w[1]])); n=len(ccx)-1
            q[w[2]]^=q[w[0]]&q[w[1]]; s[w[2]]^=1<<n
    U+= [s[i] for i in range(11,46)]
    return ccx,U,full
W=words(); tot=0
for k in range(15):
    ccx,U,full=uses(k,W)
    fac=defaultdict(list)
    for i,(x,y) in enumerate(ccx):
        for f in (x,y): fac[min(f,f^full)].append(i)
    ok=0
    for v in fac.values():
        for i in v:
            for j in v:
                if i<j and all(((u>>i)&1)==((u>>j)&1) for u in U): ok+=1
    tot+=ok; print(k,'mergeable shared-factor pairs',ok,flush=True)
print('total',tot)
