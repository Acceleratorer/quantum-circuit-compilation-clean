"""usage: loaders.py ZIP... : CCX per loader (kickmix), and whether the submission.npz arrays agree with the first zip"""
import zipfile,sys,hashlib,io,os,tempfile,re,numpy as np,kickmix as km
from concurrent.futures import ProcessPoolExecutor
def cnt(a):
    p,k=a; b=zipfile.ZipFile(p).read(f"dfthcsos/angle_k_{k}.kmb"); f=tempfile.mktemp(".kmb"); g=f+".kmx"; open(f,"wb").write(b)
    km.Circuit.from_file(f).to_file(g,format="kmx"); t=open(g).read(); os.remove(f); os.remove(g)
    return len(re.findall(r"^(?:CCX|CCZ|CSWAP)\b",t,re.M)),hashlib.sha256(b).hexdigest()[:6]
if __name__=="__main__":
    ps=sys.argv[1:]; ref=None; R={}
    with ProcessPoolExecutor(6) as ex: got=list(ex.map(cnt,[(p,k) for p in ps for k in range(15)]))
    for i,p in enumerate(ps):
        r=R[p]=got[15*i:15*i+15]; z=np.load(io.BytesIO(zipfile.ZipFile(p).read("dfthcsos/submission.npz")),allow_pickle=False); d={k:z[k] for k in z.files}
        ref=ref or d; print(p,sum(a for a,_ in r)); print("  "," ".join(f"{k}:{a}/{h}" for k,(a,h) in enumerate(r)))
        print("  ",{k:(v.shape,str(v.dtype),bool(k in ref and ref[k].shape==v.shape and np.array_equal(ref[k],v))) for k,v in d.items()})
    best=[min(((r[k][0],p,r[k][1]) for p,r in R.items())) for k in range(15)]; print("best mix",sum(b[0] for b in best),[(k,b[0],b[1].split("/")[-2]) for k,b in enumerate(best)])
