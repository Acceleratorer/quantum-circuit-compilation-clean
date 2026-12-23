"""Time-bounded Chemistry relation-span search on four-coordinate blocks."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys

import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'exp-304'))
from merged_blocks import ENGINE,SOURCE,merged_blocks


def worker(root):
    sys.path.insert(0,'tmp/exp210_kit/python/bltc')
    import builders,replay
    core=builders.thembones_module(7)
    core.make_blocks=merged_blocks
    sys.modules['chem_loaders_core']=core
    source=Path('tmp/exp258/inputs/submission.npz')
    assert hashlib.sha256(source.read_bytes()).hexdigest()==SOURCE
    with np.load(source) as archive:words=archive['angle_words']
    directory=Path('tmp/public_safe_refresh/thembones_chem_full_20261222/chem/tools')
    for name,sha in [('chem_ld2_engx',ENGINE),('chem_ld2_engine','ee079b4d50b89fcd2df27bbdbebe1c7510de839be34f34210576ecbfee4ac24b')]:
        path=directory/(name+'.py');assert hashlib.sha256(path.read_bytes()).hexdigest()==sha
        spec=importlib.util.spec_from_file_location(name,path)
        module=importlib.util.module_from_spec(spec);sys.modules[name]=module;spec.loader.exec_module(module)
    extension=sys.modules['chem_ld2_engine'];engine=sys.modules['chem_ld2_engx']
    extension.install()
    an=core.analyze(words,0,4)
    state=dict(status='searching',slot=0,parent_toffoli=244,infra=an.infra,source_npz_sha256=SOURCE,
               engine_sha256=ENGINE,extension_sha256='ee079b4d50b89fcd2df27bbdbebe1c7510de839be34f34210576ecbfee4ac24b',
               compiler_sha256=builders.TB_SHA256,levels=[],adopted=False)
    def save(): (root/'summary.json').write_text(json.dumps(state,indent=2)+'\n')
    original=engine.Engine.level_up
    def step(eng,*args,**kwargs):
        result=original(eng,*args,**kwargs)
        state['levels'].append(dict(codim=eng.codim,price=int(result[0]),perfect=bool(result[1]),evals=eng.evals,scans=eng.scans))
        save();return result
    engine.Engine.level_up=step
    save()
    eng,price,history=engine.search(an,seed=0,effort=1,max_levels=80,verbose=True)
    state.update(status='complete',price=int(price),proxy_total=an.infra+int(price),history=history,codim=eng.codim)
    if an.infra+price<244:
        prods=eng.plan(tries=4)
        text,stats=core.emit(an,prods)
        domain=replay.Domain(nv=len(words),J=5,brot=7)
        ok,reason=replay.check_ops(replay._ops_from_text(text),replay.table_batches(words,domain),0,domain)
        assert ok,reason
        state.update(exact_replay=True,emitted=stats)
        (root/'slot_0.kmx').write_text(text)
    save()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--worker',action='store_true')
    parser.add_argument('--output',type=Path,default=Path('tmp/exp305'))
    args=parser.parse_args();root=args.output
    if args.worker:worker(root);return
    root.mkdir(exist_ok=False)
    env={**os.environ,'OPENBLAS_NUM_THREADS':'1','NUMBA_CACHE_DIR':str((root/'numba_cache').resolve()),'C2_ENGX':'1','C2_SCANCAP':'16','C2_SCANLINES':'4096','C2_QGROW':'2','C2_QSWAP':'2'}
    env.pop('C2_LINECAP',None)
    with (root/'stdout.log').open('w') as out,(root/'stderr.log').open('w') as err:
        try:
            result=subprocess.run([sys.executable,'-u',str(Path(__file__).resolve()),'--worker','--output',str(root)],env=env,stdout=out,stderr=err,timeout=180)
            status=dict(state='exited',exit_code=result.returncode)
        except subprocess.TimeoutExpired:status=dict(state='time_budget',seconds=180)
    (root/'process.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps(status))


if __name__=='__main__':main()
