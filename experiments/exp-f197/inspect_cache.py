import sys
from pathlib import Path
from importlib import import_module
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
base=import_module('experiments.exp-f194.build')
m=base.loader
signs=[17,24,31,38,45]

def parse(rows):
    q=[1<<j for j in range(46)]+[0]*82
    gates=[]
    for j,s in enumerate(rows):
        op,*args=s.split()
        if op not in ('CX','CCX','X','HMR'):continue
        a=[int(t[1:]) for t in args]
        if op=='CCX':
            x,y,z=a
            gates.append((j,q[x],q[y],z))
            q[z]^=1<<(46+len(gates))
        if op=='HMR':q[a[0]]=0
        if op=='CX':q[a[1]]^=q[a[0]]
        if op=='X':q[a[0]]^=1<<46
    return gates,[v^(1<<i) for i,v in enumerate(q[11:46],11)]

if __name__=='__main__':
    for i,r in enumerate(m.load()):
        g,out=parse(r)
        scratch=[j for j,t in enumerate(g) if t[-1]>=46]
        use=[sum(((x|y)>>(47+j))&1 for _,x,y,_ in g) for j in scratch]
        print(i,len(scratch),sum(n==0 for n in use),sorted(use)[:8],[(j,sum((x|y)>>j&1 for _,x,y,_ in g)) for j in signs],sum(any(x>>(47+j)&1 for x in out) for j in scratch))
