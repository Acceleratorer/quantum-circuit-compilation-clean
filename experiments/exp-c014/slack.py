# For each loader: domain = 1219 addresses x {forward start old, reverse start new} = 2438 points.
import numpy as np, sys
from kmb import parse
from sim import words, bits, batch, NA
def pack(v): return int.from_bytes(np.packbits(v,bitorder='little').tobytes(),'little')
class Basis:  # GF(2) span over python ints
    def __init__(s): s.b={}
    def red(s,v):
        while v:
            h=v.bit_length()-1
            if h not in s.b: return v
            v^=s.b[h]
        return 0
    def add(s,v):
        v=s.red(v)
        if v: s.b[v.bit_length()-1]=v
        return bool(v)
def analyze(k,W):
    h,meta,it=parse(f'base/dfthcsos/angle_k_{k}.kmb'); nq=h[2]
    a=np.tile(np.arange(NA),2)
    q=[0]*nq
    for i in range(11): q[i]=pack((a>>i)&1)
    st=np.vstack([bits(batch(W,k-1)),bits(batch(W,k))])
    for i in range(35): q[11+i]=pack(st[:,i])
    full=(1<<(2*NA))-1
    seen={}; rep=0; inspan=0; prods=Basis()
    for op,w,b,c,ang in it:
        if c is not None: continue
        if op==33: q[w[1]]^=q[w[0]]
        elif op==34: q[w[0]],q[w[1]]=q[w[1]],q[w[0]]
        elif op==17: q[w[0]]^=full
        elif op==16: q[w[0]]=0
        elif op==49:
            p=q[w[0]]&q[w[1]]
            L=Basis(); L.add(full)
            for x in q: L.add(x)
            if L.red(p)==0: inspan+=1
            elif p in seen: rep+=1
            seen[p]=1
            q[w[2]]^=p
    return rep,inspan
if __name__=="__main__":
  W=words(); tot=[0,0]
  for k in range(15):
    r=analyze(k,W); tot[0]+=r[0]; tot[1]+=r[1]; print(k,'recomputed',r[0],'already in live span',r[1],flush=True)
  print('total',tot)
