"""Exact change of error_2^2 (mHa^2) for single-cell word moves of the two-body rows, weights fixed."""
import time; from chem import *
p,inp=load(); W=p["angle_words"].astype(int); E=p["tree_edges"]; T=np.load("T.npy")
t0=time.time(); u=leaves(W,E)[N:]; Y=svec(u); w=inp.w; nb=1143; g=np.repeat(np.arange(9),127); wb=w.reshape(nb,45); ww=(wb**2).sum(1)
X=np.concatenate([w[r].T@Y[g==r] for r in range(9)]); R=(X.T@X-T); print("err2 mHa",1e3*np.linalg.norm(R))
ev,Q=np.linalg.eigh(R); o=np.argsort(-abs(ev))[:1200]; Qe=(Q[:,o]*np.sqrt(abs(ev[o]))).astype(np.float32); sg=np.sign(ev[o]).astype(np.float32); print("R tail",np.sqrt((np.sort(abs(ev))[:-1200]**2).sum())*1e3)
# dX_c=w_c D (D=y'-y); M=sum_c w_c X_c ; dG = D M^T + M D^T + ww D D^T
M=np.concatenate([wb[g==r]@X[45*r:45*r+45] for r in range(9)]); RM=M@R; MM=(M*M).sum(1)
def price(rows,V):
    D=svec(V)-Y[rows]; dm=(D*M[rows]).sum(1); dd=(D*D).sum(1); q=((D.astype(np.float32)@Qe)**2)@sg; wk=ww[rows]
    return 1e6*(2*(2*(D*RM[rows]).sum(1)+wk*q)+2*dd*MM[rows]+2*dm**2+4*wk*dd*dm+wk**2*dd**2)
# check exactness
rng=np.random.default_rng(1)
for _ in range(3):
    b=rng.integers(nb); c=rng.integers(75); W2=W.copy(); W2[N+b,c]=(W2[N+b,c]+2)%128; v=leaves(W2[N+b:N+b+1],E); D=svec(v)[0]-Y[b]; X2=X.copy(); X2[45*g[b]:45*g[b]+45]+=np.outer(wb[b],D)
    print("check",price(np.array([b]),v)[0],1e6*(np.linalg.norm(X2.T@X2-T)**2-np.linalg.norm(R)**2))
steps=[1,-1,2,-2,3,-3,4,-4]; P=np.zeros((len(steps),nb,75),np.float32)
for si,s in enumerate(steps):
    for c in range(75):
        W2=W[N:].copy(); W2[:,c]=(W2[:,c]+s)%128; P[si,:,c]=price(np.arange(nb),leaves(W2,E))
    print(s,round(time.time()-t0,1),"s quantiles of price",np.quantile(P[si],[0,.01,.05,.1,.25,.5,.9]).round(3),flush=True)
np.save("P.npy",P)
