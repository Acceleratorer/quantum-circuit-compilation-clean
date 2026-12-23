from pathlib import Path
import struct, hashlib, shutil, zipfile, json
from collections import defaultdict
from functools import lru_cache
import numpy as np
from numba import njit

stage = Path('tmp/exp197_work')
stage.mkdir(parents=True, exist_ok=True)
dqi = stage/'v4'/'dqi.kmb'

def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<22),b''): h.update(b)
    return h.hexdigest()

def packet_index(path):
    with path.open('rb') as f:
        header=f.read(104)
        for _ in range(struct.unpack_from('<I',header,28)[0]):
            tag,n=struct.unpack('<QQ',f.read(16)); f.seek(n,1)
        p={}
        while h:=f.read(16):
            tag,n=struct.unpack('<QQ',h); p[tag]=(f.tell(),n); f.seek(n,1)
    return p

pack=packet_index(dqi)
def column(key,dtype='<u4'):
    s,n=pack[key]; return np.memmap(dqi,mode='r',dtype=dtype,offset=s,shape=n//np.dtype(dtype).itemsize)
ops=column(1,'u1'); X,Y,Z,P,R,S,B,C=[column(i) for i in range(2,10)]
CHUNK=1<<20
def operand_counts(operations):
    group=(operations&127)>>4; counts=np.bincount(group,minlength=8)
    return np.array([counts[3],counts[2],counts[1]+counts[5],counts[4]+counts[5],np.count_nonzero(operations>=128)],dtype=np.int64)
checkpoint=[np.zeros(5,dtype=np.int64)]
for left in range(0,len(ops),CHUNK): checkpoint.append(checkpoint[-1]+operand_counts(ops[left:left+CHUNK]))
assert checkpoint[-1].tolist()==list(map(len,[X,P,S,B,C]))
@lru_cache(None)
def cursor(position):
    chunk=position//CHUNK
    return (checkpoint[chunk]+operand_counts(ops[chunk*CHUNK:position])).tolist()
def window(a,b):
    i,j,k,t,u=cursor(a); ans=[]
    table={0:'NEG',1:'POP',16:'Z',17:'X',18:'R',32:'CZ',33:'CX',34:'S',48:'CCZ',49:'CCX',64:'B0',65:'B1',66:'BI',80:'H',129:'IF'}
    for l in range(a,b):
        g=int(ops[l]); f=g&127; v=[table[129 if g==129 else f]]
        if f>>4==3: v.extend([X[i],Y[i],Z[i]]); i+=1
        if f>>4==2: v.extend([P[j],R[j]]); j+=1
        if f>>4 in [1,5]: v.append(S[k]); k+=1
        if f>>4 in [4,5]: v.append('b'+str(B[t])); t+=1
        if g>=128: v.append('?'+str(C[u])); u+=1
        ans.append(' '.join(map(str,v)))
    return ans
def encode(rows):
    tag={'NEG':0,'POP':1,'Z':16,'X':17,'R':18,'CZ':32,'CX':33,'S':34,'CCZ':48,'CCX':49,'B0':64,'B1':65,'BI':66,'H':80,'IF':1}
    out={k:bytearray() for k in range(1,10)}
    for row in rows:
        name,*args=row.split(); op=tag[name]
        if args and args[-1].startswith('?'):
            op|=128; out[9].extend(struct.pack('<I',int(args.pop()[1:])))
        out[1].append(op)
        keys={0:(),1:(7,),2:(5,6),3:(2,3,4),4:(8,),5:(7,8)}[(op&127)>>4]
        assert len(keys)==len(args)
        for k,arg in zip(keys,args): out[k].extend(struct.pack('<I',int(arg.removeprefix('b'))))
    return out
def write_program(edits,dest):
    changes=defaultdict(list); shift=defaultdict(int); last=0
    for a,b,old,new in sorted(edits):
        assert last<=a<b and window(a,b)==old; last=b
        assert sum(x.startswith('IF ') for x in new)-new.count('POP')==sum(x.startswith('IF ') for x in old)-old.count('POP')
        before,after=encode(old),encode(new)
        for k in range(1,10):
            if k==1: lo,hi=a,b
            else:
                slot={2:0,3:0,4:0,5:1,6:1,7:2,8:3,9:4}[k]; lo,hi=4*cursor(a)[slot],4*cursor(b)[slot]
            assert hi-lo==len(before[k])
            if before[k]!=after[k]: changes[k].append((lo,hi,before[k],after[k])); shift[k]+=len(after[k])-len(before[k])
    with dqi.open('rb') as src,dest.open('wb') as out:
        head=bytearray(src.read(104))
        for field,k in enumerate([1,2,5,7,8,9]):
            width=1 if k==1 else 4; i=32+8*field; n=struct.unpack_from('<Q',head,i)[0]
            assert n*width==pack[k][1] and shift[k]%width==0; struct.pack_into('<Q',head,i,n+shift[k]//width)
        out.write(head)
        def transfer(n):
            while n:
                block=src.read(min(1<<22,n)); assert block; out.write(block); n-=len(block)
        transfer(pack[1][0]-16-104)
        for k,(addr,n) in pack.items():
            assert struct.unpack('<QQ',src.read(16))==(k,n) and src.tell()==addr
            out.write(struct.pack('<QQ',k,n+shift[k]))
            for lo,hi,old,new in changes[k]:
                assert addr+lo>=src.tell(); transfer(addr+lo-src.tell()); assert src.read(hi-lo)==old; out.write(new)
            transfer(addr+n-src.tell())
        assert not src.read(1)
    print('written',dest.stat().st_size,'sha',sha(dest), 'shiftops',shift[1], 'cxbytes',shift[2],flush=True)

@njit
def cancellations(op,x,y,z,p,r,s,b,c):
    w=np.full(900,-1,np.int64); a=w.copy(); cx=np.full((900,900),-1,np.int64); last=w.copy(); tx=last.copy(); ty=last.copy(); cut=-1; i=j=0; drop=np.zeros(len(op),np.bool_)
    for at in range(len(op)):
        g=op[at]; f=g&127
        if (f>>4)==2:
            u,v=p[j],r[j]; j+=1
            if g!=33: cut=at; continue
            prev=cx[u,v]
            if prev>cut and w[u]<prev and a[v]<prev: drop[prev]=True; drop[at]=True; cx[u,v]=-1
            else: cx[u,v]=at; a[u]=at; w[v]=at
        elif (f>>4)==3:
            u,v,t=x[i],y[i],z[i]; i+=1
            if g!=49: cut=at; continue
            prev=last[t]
            if u>v: u,v=v,u
            if prev>cut and tx[t]==u and ty[t]==v and max(w[u],w[v],a[t])<prev: drop[prev]=True; drop[at]=True; last[t]=-1
            else: last[t]=at; tx[t]=u; ty[t]=v; a[u]=at; a[v]=at; w[t]=at
        else: cut=at
    assert i==len(x) and j==len(p); return drop
def prune(path,output):
    meta=packet_index(path); wires=[]
    for i in range(1,10):
        start,n=meta[i]; wires.append(np.memmap(path,mode='r',dtype='u1' if i==1 else '<u4',offset=start,shape=n if i==1 else n//4))
    codes=wires[0]; skip=cancellations(*wires); hist=np.bincount(codes[skip],minlength=256)
    assert hist.sum()==hist[33]+hist[49] and hist[33]%2==0 and hist[49]%2==0
    print('COMMUTATION',dict(CX=int(hist[33]),CCX=int(hist[49])),flush=True)
    masks={1:skip}
    for group in (2,3):
        mm=[]
        for lo in range(0,len(skip),1<<21):
            span=slice(lo,lo+(1<<21)); mm.append(skip[span][((codes[span]&127)>>4)==group])
        keep=np.concatenate(mm)
        for idx in ([2,3,4] if group==3 else [5,6]): assert len(keep)==len(wires[idx-1]); masks[idx]=keep
    with path.open('rb') as src,output.open('wb') as dst:
        h=bytearray(src.read(104))
        for j,key in enumerate([1,2,5]):
            assert struct.unpack_from('<Q',h,32+8*j)[0]==len(wires[key-1]); struct.pack_into('<Q',h,32+8*j,len(wires[key-1])-int(masks[key].sum()))
        dst.write(h); dst.write(src.read(meta[1][0]-120))
        for idx,(start,n) in meta.items():
            assert src.tell()==start-16 and struct.unpack('<QQ',src.read(16))==(idx,n)
            if idx not in masks:
                dst.write(struct.pack('<QQ',idx,n)); left=n
                while left:
                    part=src.read(min(1<<22,left)); assert part; dst.write(part); left-=len(part)
                continue
            arr=wires[idx-1]; count=len(arr)-int(masks[idx].sum()); dst.write(struct.pack('<QQ',idx,count*arr.itemsize))
            for l in range(0,len(arr),1<<20):
                sub=slice(l,l+(1<<20)); dst.write(arr[sub][~masks[idx][sub]].tobytes())
            src.seek(start+n)
        assert not src.read(1)
    return int(hist[33]),int(hist[49])

base=122404630
right=[692,254,355,483,300,585]; targets=[7,83,26,219,189,78]; inputs=[40]+targets[:-1]
branch=['CCX 261 268 69','CCX 69 523 40']+[f'CCX {x} {y} {z}' for x,y,z in zip(inputs,right,targets)]
for it in branch[-2::-1]:
    _,u,v,w=it.split(); branch.extend([f'H {w} b49141',f'CZ {u} {v} ?49141'])
direct=['CCX 261 268 69','CCX 69 523 78','H 69 b49141','CZ 261 268 ?49141']
assert len(branch)==22 and len(direct)==4 and window(base,base+len(branch))==branch
partial=stage/'direct.kmb'; write_program([(base,base+len(branch),branch,direct)],partial)
loc=stage/'folded.kmb'; dx,dt=prune(partial,loc); digest=sha(loc)
print('target',digest,'dx',dx,'dt',dt,flush=True)
assert digest=='6c718bf4dc78dd4e605cab17e1fcea277a4d3354b8fb8741dc69d7946bb84820' and (dx,dt)==(2915180,0)
print('SUCCESS')
