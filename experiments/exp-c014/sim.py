import numpy as np
from kmb import parse
NA=1219
def words(): return np.load('base/dfthcsos/submission.npz')['angle_words']
def bits(Wb):  # (n,5) words -> (n,35) bool, word-major, little-endian bits
    return np.array([(Wb[:,j]>>i)&1 for j in range(5) for i in range(7)],bool).T
def batch(W,k): return W[:,5*k:5*k+5] if k>=0 else np.zeros((len(W),5),int)
def run(path,W,k,rev=False):
    """Classical run on all addresses; word regs start at old (or new if rev). Returns state, ccx input pairs."""
    h,meta,it=parse(path); nq=h[2]
    S=np.zeros((nq,NA),bool); a=np.arange(NA)
    for i in range(11): S[i]=(a>>i)&1
    S[11:46]=bits(batch(W,k) if rev else batch(W,k-1)).T
    ccx=[]; ph={}
    for op,w,b,c,ang in it:
        if c is not None: continue
        if op==33: S[w[1]]^=S[w[0]]
        elif op==34: S[[w[0],w[1]]]=S[[w[1],w[0]]]
        elif op==49: ccx.append((w,S[w[0]].copy(),S[w[1]].copy())); S[w[2]]^=S[w[0]]&S[w[1]]
        elif op==17: S[w[0]]^=True
        elif op==16 and b is not None: S[w[0]]=False
        else: raise SystemExit(f'op {op}')
    return S,ccx
if __name__=='__main__':
    W=words()
    for k in range(15):
        S,ccx=run(f'base/dfthcsos/angle_k_{k}.kmb',W,k)
        ok=(S[11:46].T==bits(batch(W,k))).all() and not S[46:].any()
        print(k,'ok' if ok else 'BAD',len(ccx))
