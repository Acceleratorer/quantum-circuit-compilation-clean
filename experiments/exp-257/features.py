"""Exact fixed-measurement-branch feature tracing for benign InvSqrt phases."""
from fractions import Fraction
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import re
import sys

import kickmix as km
import numpy as np


def unpack(value,n):
    raw=np.frombuffer(value.to_bytes((n+7)//8,'little'),dtype=np.uint8)
    return np.unpackbits(raw,bitorder='little',count=n)


def half_to_units(angle):
    n,d=angle.as_integer_ratio()
    return (((n<<64)//d+1)>>1)&((1<<64)-1)


def trace(text,xs,width=22,nq=36,outcome=0,observer=None):
    xs=np.asarray(xs,dtype=np.uint64)
    n=len(xs);full=(1<<n)-1
    initial=[int.from_bytes(np.packbits(((xs>>i)&1).astype(np.uint8),bitorder='little').tobytes(),'little')
             for i in range(width)]
    q=initial+[0]*(nq-width)
    bits={};stack=[True];parity=0;contributions=[];features=[];lines=[];angles=[]
    rng=np.random.default_rng(outcome)
    for line_number,line in enumerate(text.splitlines()):
        p=line.split()
        if not p:continue
        op=p[0]
        if op in ('REGISTER','APPEND_TO_REGISTER'):continue
        conditional='if' in p
        if conditional:
            at=p.index('if')
            assert at+2==len(p) and re.fullmatch(r'b\d+',p[at+1])
            condition=bool(bits.get(p[at+1],0));p=p[:at]
        else:condition=True
        if op=='PUSH_CONDITION':stack.append(stack[-1] and condition);continue
        if op=='POP_CONDITION':
            assert len(stack)>1
            stack.pop();continue
        active=stack[-1] and condition
        if op=='Z_POW':
            angle=Fraction(p[2]);function=q[int(p[1][1:])] if active else 0
            contributions.append((function,angle))
            if angle%Fraction(1,4):
                features.append(function);lines.append(line_number);angles.append(p[2])
        if not active:continue
        if op=='X':q[int(p[1][1:])]^=full
        elif op=='CX':q[int(p[2][1:])]^=q[int(p[1][1:])]
        elif op=='CCX':q[int(p[3][1:])]^=q[int(p[1][1:])]&q[int(p[2][1:])]
        elif op=='SWAP':
            a,b=(int(x[1:]) for x in p[1:]);q[a],q[b]=q[b],q[a]
        elif op=='CSWAP':
            a,b,c=(int(x[1:]) for x in p[1:]);d=q[a]&(q[b]^q[c]);q[b]^=d;q[c]^=d
        elif op=='HMR':
            a=int(p[1][1:]);measurement=outcome if outcome in (0,1) else int(rng.integers(2))
            if measurement:parity^=q[a]
            q[a]=0;bits[p[2]]=measurement
        elif op=='BIT_INVERT':bits[p[1]]=1-bits.get(p[1],0)
        elif op=='NEG':parity^=full
        elif op in ('Z','CZ','CCZ'):
            f=full
            for wire in p[1:]:f&=q[int(wire[1:])]
            parity^=f
        else:assert op=='Z_POW',op
        if observer is not None:observer(line_number,op,tuple(q))
    assert len(stack)==1
    assert q[:width]==initial and not any(q[width:]),'Input/scratch restoration failed'
    phase=unpack(parity,n).astype(np.uint64)<<np.uint64(63)
    with np.errstate(over='ignore'):
        for function,angle in contributions:
            phase+=unpack(function,n).astype(np.uint64)*np.uint64(half_to_units(angle))
    f=np.empty((n,len(features)),dtype=np.uint8)
    for i,function in enumerate(features):f[:,i]=unpack(function,n)
    coeff=[]
    for angle in angles:
        c=(Fraction(angle)/2)%1
        if c>Fraction(1,2):c-=1
        coeff.append(float(c))
    return dict(F=f,phase=phase,coeff_turns=np.asarray(coeff),rotation_lines=np.asarray(lines),angles=angles)


def official(verifier_dir):
    path=Path(verifier_dir)/'verify_submission_invsqrt.py'
    spec=importlib.util.spec_from_file_location('exp257_official_invsqrt',path)
    mod=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=mod
    spec.loader.exec_module(mod)
    return mod


def run(source,verifier_dir,output,max_x=3133452):
    root=Path(output)
    assert not root.exists(),'Use a new output directory'
    root.mkdir(parents=True)
    text=Path(source).read_text()
    circuit=km.Circuit(text);raw=io.BytesIO();circuit.to_file(raw,format='kmb')
    sha=hashlib.sha256(raw.getvalue()).hexdigest()
    assert sha=='56938053beb580577bfbd63c43619f4cb80f5b9ed845e6838626166d17e809e5'
    verifier=official(verifier_dir)
    spec=verifier.ProblemSpecInvSqrt.for_n_p(10)
    assert 1<=int(max_x)<=spec.max_x
    xs=np.arange(1,int(max_x)+1,dtype=np.uint64)
    traced=trace(text,xs)
    assert traced['F'].shape==(len(xs),33)
    target,tol=verifier.reference_values(spec,xs)
    with np.errstate(over='ignore'):difference=(traced['phase']-target).view(np.int64)
    error=difference.astype(float)*2.**-64
    tolerance=tol.astype(float)*2.**-64
    ratio=np.abs(error)/tolerance
    assert np.all(np.abs(difference.astype(float))<=tol.astype(float)), 'Fixed-branch baseline phase failed'
    # Samples cover multiple assignments of measurement bits, not every history.
    sampled=np.concatenate([np.arange(1,min(19600,int(max_x))+1),
                            np.random.default_rng(257).integers(1,int(max_x)+1,size=20000)]).astype(np.uint64)
    baseline=trace(text,sampled)
    pattern_rows=[]
    for pattern in (1,257,258,259,260):
        other=trace(text,sampled,outcome=pattern)
        same_f=bool(np.array_equal(other['F'],baseline['F']))
        same_p=bool(np.array_equal(other['phase'],baseline['phase']))
        assert same_f and same_p,'Measurement-pattern dependence in sampled features/phases'
        pattern_rows.append(dict(pattern=pattern,same_features=same_f,same_phase=same_p))
    np.savez_compressed(root/'features.npz',F=traced['F'],base_error_turns=error,
                        tolerance_turns=tolerance,coeff_turns=traced['coeff_turns'],rotation_lines=traced['rotation_lines'])
    metadata=dict(source_sha256=sha,source_kmx_sha256=hashlib.sha256(Path(source).read_bytes()).hexdigest(),
                  feature_file_sha256=hashlib.sha256((root/'features.npz').read_bytes()).hexdigest(),
                  verifier_sha256=hashlib.sha256((Path(verifier_dir)/'verify_submission_invsqrt.py').read_bytes()).hexdigest(),
                  status='fixed_measurement_branch_checked',scope='All selected x, HMR outcome0 branch; not all measurement histories or native verification',
                  input_count=len(xs),max_x=int(max_x),rotations=33,rotation_half_turns=traced['angles'],
                  worst_error_over_tolerance=float(ratio.max()),worst_x=int(ratio.argmax())+1,
                  min_slack_turns=float(np.min(tolerance-np.abs(error))),
                  sampled_measurement_input_count=len(sampled),sampled_measurement_patterns=pattern_rows)
    (root/'metadata.json').write_text(json.dumps(metadata,indent=2)+'\n')
    print(json.dumps({k:v for k,v in metadata.items() if k!='rotation_half_turns'}),flush=True)


if __name__=='__main__':run(*sys.argv[1:])
