"""Exhaustive independent classical-state checks for the window synthesizer."""
import numpy as np
from window import apply,product_ops,segments,solve,project,CONST


class Span:
    def __init__(self,old=None):self.piv={} if old is None else dict(old)
    def reduce(self,value,tag=0):
        while value:
            p=value.bit_length()-1
            if p not in self.piv:break
            v,c=self.piv[p];value^=v;tag^=c
        return value,tag
    def add(self,value,tag=0):
        value,tag=self.reduce(value,tag)
        if value:self.piv[value.bit_length()-1]=(value,tag);return True
        return False
    def copy(self):return Span(self.piv)
    def __len__(self):return len(self.piv)


def fixture(bits):
    n=1<<bits
    return [sum(((state>>q)&1)<<state for state in range(n)) for q in range(bits)],(1<<n)-1


w,full=fixture(6)
ops=[('CCX',[0,1,3],None),('CCX',[0,2,4],None),('CX',[1,2],None),('CCX',[0,2,5],None),('CX',[1,2],None)]
new,report=solve(ops,w,{3,4,5},full,Span)
assert report['accepted'] and report['saved_ccx']==1,report
a=w.copy();b=w.copy()
for op in ops:apply(a,op,full)
for op in new:apply(b,op,full)
assert a==b
assert not solve(ops[:2],w,{3,4,5},full,Span)[1]['accepted']
alias=w.copy();alias[1]=alias[0]
single=[('CCX',[0,1,3],None)]
new,r=solve(single,alias,{3,4,5},full,Span)
assert r['accepted'] and r['inserted_ccx']==0
rng=np.random.default_rng(298)
span=Span();span.add(full,CONST)
for q in range(3):span.add(w[q],1<<q)
for _ in range(20):
    a=int(rng.integers(0,1<<63));b=int(rng.integers(0,1<<63))
    assert project(span,a^b)[0]==project(span,a)[0]^project(span,b)[0]
for _ in range(100):
    first=int(rng.integers(1,16));second=int(rng.integers(1,16))
    if first==second:continue
    if rng.integers(2):first|=CONST
    if rng.integers(2):second|=CONST
    initial,full=fixture(7)
    def value(mask):
        result=full if mask&CONST else 0
        for q in range(4):
            if mask>>q&1:result^=initial[q]
        return result
    expected=initial.copy();product=value(first)&value(second)
    for q in (4,6):expected[q]^=product
    actual=initial.copy()
    for op in product_ops(first,second,[4,6]):apply(actual,op,full)
    assert actual==expected
barrier=[('CX',[0,1],None),('HMR',[2,'b0'],None),('CZ',[0,1],'b0'),('CCX',[0,1,3],None)]
assert list(segments(barrier))==[(0,1),(3,4)]
print('PASS: beneficial 3-to-2 synthesis, no-budget rejection, affine repair, exhaustive affine-product states and phase barriers')
