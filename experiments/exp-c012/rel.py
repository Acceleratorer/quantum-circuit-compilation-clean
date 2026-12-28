import zipfile,io,numpy as np
z=np.load(io.BytesIO(zipfile.ZipFile("../daily-scan/nb-1228/z-youi/submission.zip").read("dfthcsos/submission.npz")))
W=z["angle_words"].astype(int); bits=((W[:,:,None]>>np.arange(7))&1).astype(np.uint8); a=np.arange(1219)
vec=lambda b:int.from_bytes(np.packbits(b.astype(np.uint8),bitorder="little").tobytes(),"little")
S=[vec(a//16==h) for h in range(77)]+[vec(a%16==l) for l in range(16)]
S2=S+[vec((a//16==h)&(a%16==l)) for h in (76,) for l in range(3)]
def basis(vs):
    p={}
    for v in vs:
        while v:
            l=v.bit_length()
            if l not in p: p[l]=v; break
            v^=p[l]
    return p
def null(vs,base):
    p={k:(v,0) for k,v in base.items()}; out=[]
    for i,v in enumerate(vs):
        c=1<<i
        while v:
            l=v.bit_length()
            if l not in p: p[l]=(v,c); break
            v^=p[l][0]; c^=p[l][1]
        else: out.append(c)
    return out
B=basis(S); par=vec(a%4==3); print("dim S",len(B))
name=lambda c:"+".join(f"s{i//7}b{i%7}" for i in range(35) if c>>i&1)
old=S[:]
for k in range(15):
    d=bits[:,5*k:5*k+5].reshape(1219,35)^(bits[:,5*k-5:5*k].reshape(1219,35) if k else 0)
    r=null([vec(d[:,i]) for i in range(35)],B); print(k,"relations",len(r),[name(c) for c in r])
r=null([vec(bits[:,e,b]) for e in range(75) for b in range(7)],B); print("total relations over the whole table",len(r))
for row in ("one-body rows 0..75",): print(row)
