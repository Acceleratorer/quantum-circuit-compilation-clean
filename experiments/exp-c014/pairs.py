import numpy as np
from collections import defaultdict
from kmb import parse
from sim import words, bits, batch, NA
from slack import pack
def ops(k,W):
    h,meta,it=parse(f'base/dfthcsos/angle_k_{k}.kmb'); nq=h[2]
    a=np.tile(np.arange(NA),2); q=[0]*nq
    for i in range(11): q[i]=pack((a>>i)&1)
    st=np.vstack([bits(batch(W,k-1)),bits(batch(W,k))])
    for i in range(35): q[11+i]=pack(st[:,i])
    full=(1<<(2*NA))-1; res=[]
    for op,w,b,c,ang in it:
        if c is not None: continue
        if op==33: q[w[1]]^=q[w[0]]
        elif op==34: q[w[0]],q[w[1]]=q[w[1]],q[w[0]]
        elif op==17: q[w[0]]^=full
        elif op==16: q[w[0]]=0
        elif op==49:
            res.append((q[w[0]],q[w[1]])); q[w[2]]^=q[w[0]]&q[w[1]]
    return res,full
if __name__=="__main__":
    W=words()
    for k in (0,3,11):
        res,full=ops(k,W)
        fac=defaultdict(list)
        for i,(x,y) in enumerate(res):
            for f in (x,y): fac[min(f,f^full)].append(i)
        share=sum(len(v)-1 for v in fac.values() if len(v)>1)
        big=sorted((len(v) for v in fac.values()),reverse=True)[:8]
        print(k,len(res),'distinct factors',len(fac),'shared extra',share,'top multiplicity',big)
