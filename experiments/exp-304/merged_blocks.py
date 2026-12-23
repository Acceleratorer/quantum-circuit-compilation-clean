"""Bounded wider-block Chemistry relation-span screen; exact replay gates adoption."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import time

import numpy as np

SOURCE='06e259ba9cfda30b26905149977e8ab8e0bf294247a00de488081d7c73e69e30'
ENGINE='5bf1c63d857d3ace57d7d04ebb784400384d5d1a176d4c1b65cac6f46b9d78c0'


def merged_blocks(an,supp,nb):
    classes={}
    for t in range(an.nl):
        count=sum(bool(s>>t&1) for s in supp)
        if count:
            signature=tuple(bool(ym>>t&1) for ym in an.ymasks)
            classes.setdefault(signature,[]).append(t)
    return [ts[i:i+4] for ts in classes.values() for i in range(0,len(ts),4)]


def main():
    root=Path('tmp/exp304');root.mkdir(exist_ok=False)
    source=Path('tmp/exp258/inputs/submission.npz')
    assert hashlib.sha256(source.read_bytes()).hexdigest()==SOURCE
    with np.load(source) as archive:words=archive['angle_words']
    sys.path.insert(0,'tmp/exp210_kit/python/bltc')
    import builders,replay
    core=builders.thembones_module(7)
    sys.modules['chem_loaders_core']=core
    path=Path('tmp/public_safe_refresh/thembones_chem_full_20261222/chem/tools/chem_ld2_engx.py')
    assert hashlib.sha256(path.read_bytes()).hexdigest()==ENGINE
    spec=importlib.util.spec_from_file_location('exp304_safe_chem_engine',path)
    engine=importlib.util.module_from_spec(spec);spec.loader.exec_module(engine)
    core.make_blocks=merged_blocks
    report=dict(source_npz_sha256=SOURCE,engine_sha256=ENGINE,compiler_sha256=builders.TB_SHA256,
                scope='Benign Chemistry only; finite wider-block relation-span screen, not a general bound.',
                status='running',rows=[])
    domain=replay.Domain(nv=len(words),J=5,brot=7)
    expected=replay.table_batches(words,domain)
    for slot,parent in [(0,244),(7,239),(14,199)]:
        an=core.analyze(words,slot,4)
        for mode in ('default','near_capacity','capacity'):
            tick=time.monotonic()
            eng=engine.Engine(an,0)
            caps=[eng.max_e(b) for b in range(eng.nblk)]
            evec=list(eng.bd.default_e()) if mode=='default' else [max(0,c-(3 if mode=='near_capacity' else 0)) for c in caps]
            eng.init_spans(evec)
            initial,lines=eng.price()
            price=eng.climb(30,initial,stop_at=max(0,parent-an.infra-1))
            row=dict(slot=slot,mode=mode,block_sizes=[len(b['ts']) for b in eng.binfo],
                     row_ranks=[len(b['wb']) for b in eng.binfo],caps=caps,codim=eng.codim,
                     infra=an.infra,initial_price=int(initial),price=int(price),parent=parent,
                     proxy_total=int(price)+an.infra,evals=eng.evals,adopted=False)
            if price+an.infra<parent:
                try:prods=eng.plan(tries=4)
                except RuntimeError as exc:row['extraction_error']=str(exc)
                else:
                    text,stats=core.emit(an,prods)
                    ok,reason=replay.check_ops(replay._ops_from_text(text),expected,slot,domain)
                    assert ok,reason
                    row.update(exact_replay=True,emitted=stats)
                    (root/f'slot_{slot}_{mode}.kmx').write_text(text)
            row['seconds']=time.monotonic()-tick
            report['rows'].append(row)
            (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
            print(json.dumps(row),flush=True)
    report['status']='complete'
    (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':main()
