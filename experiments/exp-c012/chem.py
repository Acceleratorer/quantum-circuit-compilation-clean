import sys,io,zipfile,numpy as np
sys.path.insert(0,"../competition_data_refresh/verifiers")
from dfthcsos import verify as V
from dfthcsos.scoreinfra import dfthc_math as M
N=76; iu=np.tril_indices(N); sc=np.where(iu[0]==iu[1],1.0,np.sqrt(2.0))
def load(path="../daily-scan/nb-1228/z-youi/submission.zip"):
    z=np.load(io.BytesIO(zipfile.ZipFile(path).read("dfthcsos/submission.npz"))); p={k:z[k] for k in z.files}
    inp=V.load_inputs({k:p[k] for k in p if k not in("angle_words","tree_edges")}); return p,inp
def target(inp):
    n=N; tei=np.asarray(inp.ref["tei"],float).copy(); d=np.arange(n)
    tei[:,:,d,d]+=0.5*inp.S[:,:,None]; tei[d,d,:,:]+=0.5*inp.S[None]
    T=tei[iu[0],iu[1]][:,iu[0],iu[1]]*sc[:,None]*sc[None]; return (T+T.T)/2
def leaves(words,edges): return M.reconstruct_u_vectors(words/64.0,edges)
def svec(u): return u[:,iu[0]]*u[:,iu[1]]*sc
