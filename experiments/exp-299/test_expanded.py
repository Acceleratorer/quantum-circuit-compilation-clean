"""Expanded dictionaries preserve exact functional witnesses and good rewrites."""
from pathlib import Path
import runpy
from expanded import dictionary,search
from window import CONST,solve

test=runpy.run_path(str(Path(__file__).resolve().parents[1]/'exp-298/test_window.py'))
Span=test['Span'];fixture=test['fixture'];apply=test['apply']
w,full=fixture(6)
affine=Span();affine.add(full,CONST)
for q in range(3):affine.add(w[q],1<<q)
# Neither signal is fixed, but their XOR is representable by fixed q0/q1.
metadata={}
signals=dictionary(affine,[w[3]^w[0],w[3]^w[1]],[0,1,2],w,full,1024,metadata)
assert (w[0]^w[1]) in [v for v,c in signals]
assert metadata['representable_original_controls']==0
ops=[('CCX',[0,1,3],None),('CCX',[0,2,4],None),('CX',[1,2],None),('CCX',[0,2,5],None),('CX',[1,2],None)]
new,record=search(ops,w,{3,4,5},full,Span)
assert record['accepted'] and record['saved_ccx']==1
a=w.copy();b=w.copy()
for op in ops:apply(a,op,full)
for op in new:apply(b,op,full)
assert a==b
for invalid in ([(w[0],1<<3)],[(w[0],(1<<0)|CONST)],[(w[0],1<<0),(w[0],1<<0)]):
    try:
        solve(ops,w,{3,4,5},full,Span,signal_factory=lambda *args:invalid)
    except AssertionError:pass
    else:raise AssertionError('Invalid dictionary witness accepted')
print('PASS: unavailable-control XORs, expanded exact synthesis, invalid/mutable/duplicate witness rejection')
