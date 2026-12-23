"""Conservative structural screen for inlining transported temporary ANDs."""
from collections import Counter,defaultdict
import hashlib
import json
from pathlib import Path
import re
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'exp-254'))
from cancel import cancel


def scan(text,window=500,nq=36,minimum_target=0):
    text,removed=cancel(text)
    lines=text.splitlines();refs=defaultdict(list)
    for i,line in enumerate(lines):
        for bit in set(re.findall(r'\bb\d+\b',line)):refs[bit].append(i)
    counts=Counter();found=[];constant=1<<nq
    for i,line in enumerate(lines):
        p=line.split()
        if not p or p[0]!='CCX' or 'if' in p:continue
        a,b,t=[int(x[1:]) for x in p[1:]]
        if t<minimum_target:continue
        A,B=1<<a,1<<b;fan=[];reason='unterminated'
        for j in range(i+1,min(len(lines),i+window)):
            s=lines[j].split();op=s[0]
            if op in ('PUSH_CONDITION','POP_CONDITION'):
                reason='guard_boundary';break
            q=[int(x[1:]) for x in s[1:] if re.fullmatch(r'q\d+',x)]
            if t in q:
                if op=='CX' and q[0]==t and 'if' not in s:
                    if (A|B)&(1<<q[1]):reason='target_in_control_form';break
                    fan.append(j);continue
                if op=='HMR' and q[0]==t and 'if' not in s:
                    m=s[2];uses=refs[m]
                    phase_only=all(k==j or (lines[k].split()[0] in ('Z','CZ','NEG') and
                                           lines[k].split()[-2:]==['if',m]) for k in uses)
                    reason='affine_phase_candidate' if phase_only else 'measurement_shared'
                    if phase_only:
                        found.append(dict(start=i,finish=j,target=t,original_controls=[a,b],fanouts=len(fan),
                                          measurement=m,fixups=[k for k in uses if k!=j],
                                          transported_A=A,transported_B=B))
                    break
                reason='other_target_use';break
            targets=[]
            if op in ('X','HMR'):targets=q[:1]
            elif op in ('CX','CCX'):targets=q[-1:]
            elif op=='SWAP':targets=q
            elif op=='CSWAP':targets=q[1:]
            hit=any((A|B)&(1<<x) for x in targets)
            if hit and ('if' in s or op in ('HMR','CCX','CSWAP')):
                reason='nonlinear_or_measurement_control_change';break
            if op=='X':
                if A&(1<<q[0]):A^=constant
                if B&(1<<q[0]):B^=constant
            elif op=='CX':
                if A&(1<<q[1]):A^=1<<q[0]
                if B&(1<<q[1]):B^=1<<q[0]
            elif op=='SWAP':
                x,y=q
                if bool(A&(1<<x))!=bool(A&(1<<y)):A^=(1<<x)|(1<<y)
                if bool(B&(1<<x))!=bool(B&(1<<y)):B^=(1<<x)|(1<<y)
        counts[reason]+=1
    return dict(scope='Structural prefilter only: target-zero and complete phase-correction proofs not performed; no rewrite',
                preprocessed_kmx_sha256=hashlib.sha256(text.encode()).hexdigest(),window=window,minimum_target=minimum_target,
                cancelled_clifford_gates=removed,counts=dict(counts),candidate_count=len(found),candidates=found)


def run(source,output):
    source=Path(source);root=Path(output);assert not root.exists(),'Use a new output directory'
    sha=hashlib.sha256(source.read_bytes()).hexdigest()
    assert sha=='be09b25a3bbfb4b0904558130dd88d1497859db68a11faa6261cfaf553a556b0'
    report=dict(source_kmx_sha256=sha,**scan(source.read_text()))
    root.mkdir(parents=True);(root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report),flush=True)


if __name__=='__main__':run(*sys.argv[1:])
