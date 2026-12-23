"""Bounded Chemistry product search with one seven-coordinate low block.

Only the upstream CMAX capacity constant changes in an ignored local copy.
An emitted analysis circuit may exceed 128 qubits and cannot be submitted.
"""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

import numpy as np

SOURCE='06e259ba9cfda30b26905149977e8ab8e0bf294247a00de488081d7c73e69e30'
ENGINE='5bf1c63d857d3ace57d7d04ebb784400384d5d1a176d4c1b65cac6f46b9d78c0'


def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);sys.modules[name]=module;spec.loader.exec_module(module)
    return module


def all_in_phase(an,supp,nb):
    classes={}
    for t in range(an.nl):
        if any(s>>t&1 for s in supp):
            signature=tuple(bool(ym>>t&1) for ym in an.ymasks)
            classes.setdefault(signature,[]).append(t)
    assert all(len(ts)<=7 for ts in classes.values())
    return list(classes.values())


def worker(root):
    sys.path.insert(0,'tmp/exp210_kit/python/bltc')
    import builders,replay
    core=builders.thembones_module(7);sys.modules['chem_loaders_core']=core
    source=Path('tmp/exp258/inputs/submission.npz');assert hashlib.sha256(source.read_bytes()).hexdigest()==SOURCE
    with np.load(source,allow_pickle=False) as z:words=z['angle_words']
    upstream=Path('tmp/public_safe_refresh/thembones_chem_full_20261222/chem/tools/chem_ld2_engx.py')
    raw=upstream.read_bytes();assert hashlib.sha256(raw).hexdigest()==ENGINE
    changed,count=re.subn(r'(?m)^CMAX = 6(\s+#.*)$',r'CMAX = 7\1',raw.decode())
    assert count==1
    generated=root/'generated';generated.mkdir()
    path=generated/'chem_ld2_engx.py';path.write_text(changed,encoding='utf-8')
    original=load('exp313_engine6',upstream);extended=load('chem_ld2_engx',path)
    domain=replay.Domain(nv=len(words),J=5,brot=7);batches=replay.table_batches(words,domain)
    # The capacity patch must preserve a supported old case, including phases.
    an=core.analyze(words,0,4)
    old=original.Engine(an,0);old.init_spans(old.bd.default_e());old_price=old.price()
    new=extended.Engine(an,0);new.init_spans(new.bd.default_e());new_price=new.price()
    assert old_price==new_price
    text,stats=core.emit(an,new.plan())
    ok,reason=replay.check_ops(replay._ops_from_text(text),batches,0,domain);assert ok,reason
    report=dict(status='searching',source_npz_sha256=SOURCE,upstream_engine_sha256=ENGINE,
                derived_engine_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),compiler_sha256=builders.TB_SHA256,
                change='CMAX6 -> CMAX7 only',compatibility=dict(old_price=list(old_price),new_price=list(new_price),
                    exact_forward_reverse_phase_scratch_replay=True,table_addresses=len(words),emitted=stats),levels=[],
                scope='Unbounded-cache analysis only. Restricted candidate lines and finite randomized search are not a general lower bound; no cap-compliant candidate or submission.')
    def save(): (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    save();print(json.dumps({'compatibility':'PASS','price':list(old_price),'replay':True}),flush=True)
    core.make_blocks=all_in_phase;core.QUBIT_CAP=256
    an=core.analyze(words,0,3);eng=extended.Engine(an,0);eng.init_spans(eng.bd.default_e())
    price,_=eng.price();price=eng.climb(60,price,stop_at=(eng.r+1)//2)
    best_price=price;best=eng.snapshot()
    for level in range(24):
        row=dict(level=level,codim=eng.codim,price=int(price),proxy_total=an.infra+int(price),infra=an.infra,
                 parent_toffoli=244,evals=eng.evals,last_priced_proposal_candidate_lines=eng.nlines,line_capacity=extended.MAXLINES,
                 last_priced_proposal_line_capacity_reached=eng.nlines==extended.MAXLINES,block_sizes=[len(b['ts']) for b in eng.binfo])
        report['levels'].append(row);save();print(json.dumps(row),flush=True)
        if price<best_price:best_price=price;best=eng.snapshot()
        if level==23:break
        previous=eng.snapshot();options=[]
        for _ in range(4):
            eng.restore(previous)
            proposal=eng.grow(0)
            if proposal is None:continue
            eng.set_block(0,proposal);p,_=eng.price()
            p=eng.climb(40,p,stop_at=(eng.r+1)//2)
            options.append((p,eng.snapshot()))
        if not options:break
        price,next_spans=min(options,key=lambda item:item[0]);eng.restore(next_spans)
        if price>best_price+2:break
    eng.restore(best)
    try:
        plan=eng.plan(tries=4)
        text,stats=core.emit(an,plan)
        ok,reason=replay.check_ops(replay._ops_from_text(text),batches,0,domain,nq=256);assert ok,reason
        report.update(extracted=True,exact_unbounded_replay=True,unbounded_emitted=stats,
                      beats_parent_toffoli=stats['toffoli']<244,cap_compliant=stats['qubits']<=128)
        (root/'unbounded.kmx').write_text(text)
    except RuntimeError as exc:report.update(extracted=False,extraction_error=str(exc))
    report.update(status='complete',best_price=int(best_price),best_spans=best)
    assert hashlib.sha256(upstream.read_bytes()).hexdigest()==ENGINE
    save()


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--worker',action='store_true');parser.add_argument('--output',type=Path,default=Path('tmp/exp313'))
    args=parser.parse_args();root=args.output
    if args.worker:worker(root);return
    root.mkdir(exist_ok=False)
    env={**os.environ,'OPENBLAS_NUM_THREADS':'1','NUMBA_CACHE_DIR':str((root/'numba_cache').resolve())}
    with (root/'stdout.log').open('w') as out,(root/'stderr.log').open('w') as err:
        try:
            result=subprocess.run([sys.executable,'-u',str(Path(__file__).resolve()),'--worker','--output',str(root)],env=env,stdout=out,stderr=err,timeout=180)
            state=dict(state='exited',exit_code=result.returncode)
        except subprocess.TimeoutExpired:state=dict(state='time_budget',seconds=180)
    (root/'process.json').write_text(json.dumps(state,indent=2)+'\n');print(json.dumps(state))


if __name__=='__main__':main()
