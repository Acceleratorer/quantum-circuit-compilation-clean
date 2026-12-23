"""Exact high-function profiles inside retained benign Chemistry cache lifetimes."""
from collections import Counter
import argparse
from functools import lru_cache
import hashlib
import io
import json
from pathlib import Path
import sys
import zipfile

import numpy as np


def high_profile(value,n,low_bits):
    if value&((1<<n)-1)!=value>>n:return None
    width=1<<low_bits;profile=0
    for start in range(0,n,width):
        mask=(1<<min(width,n-start))-1;chunk=(value>>start)&mask
        if chunk not in (0,mask):return None
        if chunk:profile|=1<<(start//width)
    return profile


@lru_cache(None)
def anf_terms(profile,h):
    width=1<<(h-1).bit_length();values=[(profile>>i)&1 for i in range(width)]
    for b in range((width-1).bit_length()):
        for i in range(width):
            if i>>b&1:values[i]^=values[i^(1<<b)]
    return tuple(i for i in range(h) if values[i])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=Path('tmp/exp312/high_profiles.json'))
    args=parser.parse_args();output=args.output;assert not output.exists()
    source=Path('tmp/exp258/inputs/submission.npz')
    assert hashlib.sha256(source.read_bytes()).hexdigest()=='06e259ba9cfda30b26905149977e8ab8e0bf294247a00de488081d7c73e69e30'
    with np.load(source,allow_pickle=False) as z:words=z['angle_words']
    sys.path.insert(0,'tmp/exp210_kit/python/bltc')
    import replay
    import kickmix as km
    archive=Path('tmp/exp308/server_candidate/submission.zip')
    with archive.open('rb') as stream:assert hashlib.file_digest(stream,'sha256').hexdigest()=='73d766435b3c32b88f16399316e98b63a4d9a1d5ee1d037a26b406bb0f7e4ceb'
    domain=replay.Domain(nv=len(words),J=5,brot=7);batches=replay.table_batches(words,domain)
    n=len(words);h=(n+7)//8;full=(1<<h)-1
    canonical={sum(int((bank&m)==m)<<bank for bank in range(h)):m for m in range(h)}
    report=dict(status='running',low_bits=3,slots=[],
                scope='Exact finite-table census of the retained Chemistry circuits on both passes. Allocation counts do not imply canonical-monomial identity or distinctness. No new circuit or submission.')
    with zipfile.ZipFile(archive) as z:
        for slot in (0,7):
            raw=z.read(f'dfthcsos/angle_k_{slot}.kmb');c=km.Circuit.from_file(io.BytesIO(raw),format='kmb')
            buf=io.BytesIO();c.to_file(buf,format='kmx');ops=replay._ops_from_text(buf.getvalue().decode())
            ok,reason=replay.check_ops(ops,batches,slot,domain);assert ok,reason
            wires=[0]*128;wires[:11]=domain.daddr
            for q,v in replay.incoming(batches,slot,domain).items():wires[q]=v
            live={};lifetimes=[];peak=0;initial_high_carriers=[]
            for q in range(11,46):
                p=high_profile(wires[q],n,3)
                if p not in (None,0,full):initial_high_carriers.append(dict(wire=q,terms=list(anf_terms(p,h))))
            for index,(name,args,condition) in enumerate(ops):
                if condition is not None:assert name in ('Z','CZ','CCZ');continue
                target=None;new_allocation=False
                if name=='CCX':
                    a,b,target=args;product=wires[a]&wires[b]
                    if wires[target]==0 and target not in live:
                        p=high_profile(product,n,3);is_high=p not in (None,0,full)
                        live[target]=dict(start=index,wire=target,is_high=is_high,initial_profile=p if is_high else None,
                                          initial_value=product,changes=0,non_high_states=0,max_anf_terms=len(anf_terms(p,h)) if is_high else 0)
                        new_allocation=True
                    wires[target]^=product
                elif name=='CX':a,target=args;wires[target]^=wires[a]
                elif name=='X':target=args[0];wires[target]^=domain.dmask
                elif name=='HMR':
                    target=args[0]
                    if target in live:
                        row=live.pop(target)
                        if row['is_high']:
                            p=high_profile(wires[target],n,3)
                            row.update(end=index,same_function_at_erasure=wires[target]==row['initial_value'],
                                       canonical_at_allocation=canonical.get(row['initial_profile']),canonical_at_erasure=canonical.get(p))
                            del row['initial_value'];lifetimes.append(row)
                    wires[target]=0;target=None
                else:assert name in ('Z','CZ','CCZ'),name
                if target in live and live[target]['is_high'] and not new_allocation:
                    row=live[target];row['changes']+=1;p=high_profile(wires[target],n,3)
                    if p is None:row['non_high_states']+=1
                    else:row['max_anf_terms']=max(row['max_anf_terms'],len(anf_terms(p,h)))
                peak=max(peak,sum(r['is_high'] for r in live.values()))
            assert not live
            profiles=[r['initial_profile'] for r in lifetimes]
            periodic=[]
            for direction in range(1,256):
                pairs=[(bank,bank^direction) for bank in range(h) if bank<(bank^direction)<h]
                def invariant(profile):return all(((profile>>a)^(profile>>b))&1==0 for a,b in pairs)
                first=sorted(lifetimes,key=lambda r:r['start'])[:68]
                periodic.append(dict(direction=direction,overlap_pairs=len(pairs),
                                     all_profiles_invariant=sum(invariant(p) for p in profiles),
                                     first68_profiles_invariant=sum(invariant(r['initial_profile']) for r in first)))
            periodic.sort(key=lambda r:(-r['first68_profiles_invariant'],-r['all_profiles_invariant'],r['direction']))
            summary=dict(slot=slot,circuit_sha256=hashlib.sha256(raw).hexdigest(),exact_phase_scratch_replay=True,
                         high_allocations=len(lifetimes),distinct_initial_high_functions=len(set(profiles)),
                         canonical_monomial_allocations=sum(r['canonical_at_allocation'] is not None for r in lifetimes),
                         distinct_initial_canonical_monomials=len({r['canonical_at_allocation'] for r in lifetimes if r['canonical_at_allocation'] is not None}),
                         peak_tracked_high_lifetimes=peak,lifetimes_with_postallocation_writes=sum(r['changes']>0 for r in lifetimes),
                         lifetimes_with_non_high_intermediate_states=sum(r['non_high_states']>0 for r in lifetimes),
                         same_function_at_erasure=sum(r['same_function_at_erasure'] for r in lifetimes),
                         maximum_anf_terms_on_tracked_wire=max(r['max_anf_terms'] for r in lifetimes),
                         initial_high_word_carriers=initial_high_carriers,
                         best_partial_domain_periods=periodic[:5],
                         noncanonical_allocation_examples=[dict(wire=r['wire'],start=r['start'],terms=list(anf_terms(r['initial_profile'],h))) for r in lifetimes if r['canonical_at_allocation'] is None][:5])
            report['slots'].append(summary);output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(summary),flush=True)
    report['status']='complete';output.write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':main()
