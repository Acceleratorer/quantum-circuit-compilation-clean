import sys,random
sys.path.insert(0,'kit')
from vqkit.schedule import compile
regs,ops=compile(open('kit/schedules/invsqrt.sched').read())
S=4096; full=(1<<S)-1; rng=random.Random(1)
xs=[rng.randrange(1,3133453) for _ in range(S-6)]+[1,2,3,3133452,1<<20,(1<<21)-1]
q=[0]*36
for i in range(22): q[i]=sum(((x>>i)&1)<<s for s,x in enumerate(xs))
bits={}; gate=[full]; tof=0.0; hist=[]
for n,(code,a,b,cond,ang) in enumerate(ops):
    on=gate[-1]
    if code==1:
        if cond is None: gate.pop()
        else: gate.append(on&bits.get(cond,0))
        hist.append(None); continue
    if cond is not None: on&=bits.get(cond,0)
    if 0x30<=code<0x40: tof+=on.bit_count()/S
    if code==0x21: q[a[1]]^=q[a[0]]&on
    elif code==0x31: q[a[2]]^=q[a[0]]&q[a[1]]&on
    elif code==0x11: q[a[0]]^=on
    elif code in(0x22,0x32):
        x,y=a[-2:]; c=on if code==0x22 else on&q[a[0]]; d=(q[x]^q[y])&c; q[x]^=d; q[y]^=d
    elif code==0x50:
        bits[b]=bits.get(b,0)&~on|(rng.getrandbits(S)&on); q[a[0]]&=~on&full
    elif code==0x42: bits[b]=bits.get(b,0)^on
    elif code==0x40: bits[b]=bits.get(b,0)&~on
    elif code==0x41: bits[b]=bits.get(b,0)|on
    hist.append(sum(1 for w in q if w))
    if hist[-1]==36:
        B={}; dep=0
        for v in [full]+q:
            while v:
                h=v.bit_length()-1
                if h not in B: B[h]=v; break
                v^=B[h]
            else: dep+=1
        if dep: hist[-1]=('dep',dep)
peak=[i for i,h in enumerate(hist) if h==36 or isinstance(h,tuple)]
runs=[]
for i in peak:
    if runs and i-runs[-1][1]<=2: runs[-1][1]=i
    else: runs.append([i,i])
ind=sum(1 for i in peak if hist[i]==36)
from collections import Counter
print('ops',len(ops),'toffoli mean',round(tof,1),'points at 36',len(peak),'stretches',len(runs),'fully independent points',ind,'dependent',Counter(hist[i][1] for i in peak if isinstance(hist[i],tuple)))
print('points at 35',sum(h==35 for h in hist),'first/last peak',runs[0],runs[-1])
hard=[r for r in runs if any(hist[i]==36 for i in range(r[0],r[1]+1))]
print('stretches with fully independent 36 wires',len(hard),'of',len(runs))
