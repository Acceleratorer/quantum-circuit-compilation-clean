"""Additive cost (mHa^2, two-body rows; one-body rows free here) of imposing extra relations."""
import numpy as np, itertools
exec(open("rel.py").read().split("B=basis")[0].replace("import zipfile","import zipfile"))
P=np.load("P.npy"); T=W[76:]; nb=1143; rng=np.random.default_rng(0)
x1=np.where(T&1,P[1],P[0]).clip(1e-9); x2=np.where(T&2,P[3],P[2]).clip(1e-9)   # cost of flipping only bit 0 / only bit 1
h=np.arange(1219)//16; l=np.arange(1219)%16
def decode(D,cost,tries=60):
    """min over u,v of sum cost[row] where D^u(h)^v(l)=1"""
    best=(1e99,None); s=1-2*D.astype(float); c=cost*s; M=np.zeros((77,16)); M[h,l]=c
    for t in range(tries):
        v=rng.choice([-1.,1.],16)
        for _ in range(30):
            u=np.where(M@v>=0,1.,-1.); v2=np.where(M.T@u>=0,1.,-1.)
            if (v2==v).all(): break
            v=v2
        val=(cost.sum()-(M*np.outer(u,v)).sum())/2
        if val<best[0]: best=(val,(u,v))
    u,v=best[1]; F=(s*u[h]*v[l])<0; return best[0],F
full=lambda c:np.concatenate([np.full(76,1e-6),c])
if __name__=="__main__":
    B1=(W>>1)&1; B0=W&1
    print("b1 parity relation, loader k: best functionals (cost, flips, slot mask); batch k moves only")
    for k in range(1,15):
        res=[]
        for m in range(1,32):
            sl=[j for j in range(5) if m>>j&1]; D=(np.bitwise_xor.reduce(B1[:,[5*k+j for j in sl]],axis=1)^np.bitwise_xor.reduce(B1[:,[5*k-5+j for j in sl]],axis=1))
            cost=full(x2[:,[5*k+j for j in sl]].min(1)); v,F=decode(D,cost,12); res.append((round(v,2),int(F.sum()),format(m,"05b")))
        print(k,sorted(res)[:4])
    print("b0 relation between batches a and b (flip cell in b only / in a only): cost per slot")
    for a_,b_ in ((0,1),(4,5),(6,7),(10,11)):
        for nm,cells in (("b",[b_]),("a",[a_])):
            print((a_,b_),nm,[round(decode(B0[:,5*a_+j]^B0[:,5*b_+j],full(sum(x1[:,5*q+j] for q in cells)),12)[0],2) for j in range(5)])
    for gr in ([0],[1,2,3,4],[5,6],[7,8,9,10],[11,12,13,14]):
        print("cost to flip b0 of a whole group per slot (mean over rows)",gr,[round(float(sum(x1[:,5*q+j] for q in gr).mean()),3) for j in range(5)])
