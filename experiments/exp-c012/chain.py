"""Cost (mHa^2, additive, weights fixed) of ONE new b1-parity relation at loader k while every existing relation survives.
A flip pattern F of batch k moves relations of loader k+1 too, so batch k may only flip slot sets orthogonal to loader k+1's
existing functionals, or the same functional has to be flipped along the chain."""
from est import *
REL={2:[31],3:[0b1101,0b10110],4:[31],6:[31],8:[31],9:[0b1110,0b10111],10:[0b1011,0b10110],12:[31],13:[0b1101,0b10110],14:[0b1111,0b10101]}
par=lambda x:bin(x).count("1")&1
B1=(W>>1)&1
def sub(k,m): return np.bitwise_xor.reduce(B1[:,[5*k+j for j in range(5) if m>>j&1]],axis=1)
def span(v):
    s={0}
    for x in v: s|={a^x for a in s}
    return s
for k in range(1,15):
    r=REL.get(k,[]); out=[]
    for m in range(1,32):
        if m in span(r): continue
        # slot sets f that violate m, keep loader k's and loader k+1's relations
        ok=[f for f in range(1,32) if par(f&m) and not any(par(f&q) for q in r+REL.get(k+1,[]))]
        if not ok: continue
        c=np.min([sum(x2[:,5*k+j] for j in range(5) if f>>j&1) for f in ok],axis=0)
        v,F=decode(sub(k,m)^sub(k-1,m),full(c),20); out.append((round(float(v),1),int(F.sum()),format(m,"05b")))
    print(k,"existing",[format(x,"05b") for x in r],"best new",sorted(out)[:3] or "none: blocked by the next loader")
