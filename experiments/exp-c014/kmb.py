import struct
from pathlib import Path
HEADER=struct.Struct('<16s4I9Q')
def parse(path):
    raw=Path(path).read_bytes(); h=HEADER.unpack_from(raw)
    # find packet section: scan for packet 0 marker after header
    off=HEADER.size
    while True:
        try:
            j,n=struct.unpack_from('<2Q',raw,off)
            if j==0 and off+16+n<=len(raw):
                o=off;ps=[];ok=True
                while o<len(raw):
                    jj,nn=struct.unpack_from('<2Q',raw,o)
                    if jj!=len(ps) or o+16+nn>len(raw): ok=False;break
                    ps.append(raw[o+16:o+16+nn]); o+=16+nn
                if ok and len(ps)==12: break
        except struct.error: raise
        off+=1
    meta=raw[HEADER.size:off]
    args={j:iter(a[0] for a in struct.iter_unpack('<I' if j!=10 else '<16s',p)) for j,p in enumerate(ps) if 2<=j<=10}
    items=[]
    for op in ps[1]:
        nq=(op>>4)&3
        w=tuple(next(args[8-nq*(nq+1)//2+k]) for k in range(nq))
        b=next(args[8]) if op&64 else None
        c=next(args[9]) if op&128 else None
        a=next(args[10]) if op&63==19 else None
        items.append((op&63,w,b,c,a))
    return h,meta,items
