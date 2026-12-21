"""Actual InvSqrt boundary contracts using exp-257's packed observer."""
from pathlib import Path
import argparse, hashlib, importlib.util, json, time
import numpy as np
from adapter import FLAGS


def packed(values):
    return int.from_bytes(np.packbits(values, bitorder='little').tobytes(), 'little')


def main():
    p=argparse.ArgumentParser(); p.add_argument('--full',action='store_true'); args=p.parse_args()
    spec=importlib.util.spec_from_file_location('invsqrt_features',Path(__file__).parents[1]/'exp-257/features.py')
    features=importlib.util.module_from_spec(spec); spec.loader.exec_module(features)
    source=Path('tmp/exp258/invsqrt.kmx'); text=source.read_text(); lines=text.splitlines()
    audit=json.loads(Path('tmp/exp265/route_audit.json').read_text())
    assert audit['kmb_to_kmx_verified']
    assert hashlib.sha256(source.read_bytes()).hexdigest()==audit['kmx_sha256']
    start,end=audit['region_zero_based_half_open']
    # Observer skips inactive phase repairs; observe the last active data operation.
    output_boundary=max(i for i in range(start,end) if lines[i].split()[0] in {'CX','SWAP','CSWAP'})+1
    if args.full:
        xs=np.arange(1,3133453,dtype=np.uint64)
    else:
        rng=np.random.default_rng(265); values=set()
        for j in range(11):
            lo,hi=4**j,min(4**(j+1)-1,3133452)
            values.update([lo,min(lo+1,hi),max(lo,hi-1),hi])
            values.update(map(int,rng.integers(lo,hi+1,size=128)))
        xs=np.asarray(sorted(values),dtype=np.uint64)
    initial=[packed(((xs>>i)&1).astype(np.uint8)) for i in range(22)]
    masks=[packed(((xs>=4**j)&(xs<4**(j+1))).astype(np.uint8)) for j in range(11)]
    rows=[]; observed=None
    for pattern in (0,1,265):
        snapshots={}
        def observer(line,op,q):
            if line in (start-1,output_boundary-1): snapshots[line+1]=q
        before=time.perf_counter()
        features.trace(text,xs,outcome=pattern,observer=observer)
        qin,qout=snapshots[start],snapshots[output_boundary]
        assert list(qout[:22])==initial,'Selected output differs from x'
        profiles=[]; expected_input=[0]*20+initial[20:22]
        for j,mask in enumerate(masks):
            profile=0
            for i,wire in enumerate(FLAGS):
                value=qin[wire]&mask
                assert value in (0,mask),('Flag varies within class',j,wire)
                profile|=int(value==mask)<<i
                assert qout[wire]&mask==value
            profiles.append(profile)
            lane_rows=audit['profiles'][profile]['inverse_lane_rows']
            for lane in (0,1):
                for r,row in enumerate(lane_rows):
                    value=0
                    for k in range(10):
                        if row>>k&1: value^=initial[2*k+lane]
                    expected_input[2*r+lane]|=value&mask
        assert list(qin[:22])==expected_input,'Selected input differs from inverse route(x)'
        assert not any(qin[w] or qout[w] for w in (23,35))
        if observed is not None: assert profiles==observed
        observed=profiles; elapsed=time.perf_counter()-before
        rows.append(dict(measurement_pattern=pattern,inputs=len(xs),elapsed_seconds=elapsed,
                         class_profiles_constant=True,selected_output_equals_x=True,
                         selected_input_equals_inverse_route_x=True,scratch_boundaries_zero=True))
        print(f'pattern={pattern} inputs={len(xs)} seconds={elapsed:.3f}',flush=True)
    cuts={}
    for control in range(1,128):
        cut=sum(((control&profile).bit_count()%2)<<j for j,profile in enumerate(observed))
        if cut>>10&1: cut^=2047
        if cut: cuts.setdefault(cut,[]).append(control)
    partial=[]
    for j,profile in enumerate(observed):
        lane_rows=audit['profiles'][profile]['inverse_lane_rows']
        cols=[sum(((row>>k)&1)<<r for r,row in enumerate(lane_rows)) for k in range(min(j+1,10))]
        partial.append(dict(magnitude_class=j,flag_profile=profile,
                            legal_x_inclusive=[4**j,min(4**(j+1)-1,3133452)],
                            selected_domain_bit_count=min(22,2*j+2),
                            lane_domain_bit_count=min(j+1,10),inverse_lane_columns=cols))
    inherited=[111,127,123,115,119,103,102,100,96,32,0]
    report=dict(scope='All legal inputs' if args.full else 'Stratified sample',
                source_kmb_sha256=audit['kmb_sha256'],source_kmx_sha256=audit['kmx_sha256'],
                boundary_observations_zero_based=dict(input_after_line=start-1,output_after_line=output_boundary-1),
                selected_register='r0 / x',selected_physical_bits=list(range(22)),
                flag_profile_wire_order=list(FLAGS),class_flag_profiles=observed,
                exp221_expected_class_flag_profiles=inherited,exp221_flag_mapping_matches=observed==inherited,
                runs=rows,full_legal_x_checked=args.full,phase_claim=False,
                partial_domain_lane_maps=partial,
                partial_domain_orientation='Output x columns -> input of current route; identical lanes',
                domain_span_reason='Each class contains its leading power of4 and XOR with every lower basis bit; last class also contains bit21.',
                achievable_parity_cuts=[dict(cut=c,flag_control_masks=v) for c,v in sorted(cuts.items())],
                parity_cut_count=len(cuts),
                limitations='Three measurement histories only; no route-phase or upstream-change certification.')
    output=Path('tmp/exp265/contracts_full.json' if args.full else 'tmp/exp265/contracts_sample.json')
    output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in {'partial_domain_lane_maps','achievable_parity_cuts'}},indent=2))


if __name__=='__main__': main()
