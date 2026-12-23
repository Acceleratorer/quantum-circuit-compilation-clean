"""Price structured point-vanishing relation spans for the seven-low-coordinate case."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

import numpy as np
from merged_seven import load,all_in_phase,SOURCE,ENGINE

EXTENSION='ee079b4d50b89fcd2df27bbdbebe1c7510de839be34f34210576ecbfee4ac24b'


def worker(root):
    sys.path.insert(0,'tmp/exp210_kit/python/bltc')
    import builders,replay
    core=builders.thembones_module(7);sys.modules['chem_loaders_core']=core
    source=Path('tmp/exp258/inputs/submission.npz');assert hashlib.sha256(source.read_bytes()).hexdigest()==SOURCE
    with np.load(source,allow_pickle=False) as z:words=z['angle_words']
    previous=json.loads(Path('tmp/exp313/summary.json').read_text())
    assert previous['compatibility']['exact_forward_reverse_phase_scratch_replay'] is True
    path=Path('tmp/exp313/generated/chem_ld2_engx.py')
    assert hashlib.sha256(path.read_bytes()).hexdigest()==previous['derived_engine_sha256']
    engine=load('chem_ld2_engx',path)
    extension_path=Path('tmp/public_safe_refresh/thembones_chem_full_20261222/chem/tools/chem_ld2_engine.py')
    assert hashlib.sha256(extension_path.read_bytes()).hexdigest()==EXTENSION
    extension=load('chem_ld2_engine',extension_path);extension.install()
    core.make_blocks=all_in_phase;core.QUBIT_CAP=256
    an=core.analyze(words,0,3);probe=engine.Engine(an,0);deg=probe.degenerate()
    assert probe.nblk==1
    report=dict(status='running',source_npz_sha256=SOURCE,upstream_engine_sha256=ENGINE,
                derived_engine_sha256=previous['derived_engine_sha256'],extension_sha256=EXTENSION,
                hypothesis='Point-vanishing structured relations instead of random Grassmann starts',
                degenerate_relation_basis_dimensions=[len(r) for r in deg],rows=[],
                scope='Unbounded-cache analysis; a favorable finite-field price is only a proxy until exact extraction and replay. No 128-qubit candidate or submission.')
    def save(): (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    save()
    domain=replay.Domain(nv=len(words),J=5,brot=7);batches=replay.table_batches(words,domain)
    for requested in (15,20,24,32,40,48):
        eng=engine.Engine(an,0);eng.prefer_degenerate=True
        spans=[list(deg[0][:min(requested,eng.max_e(0))])];eng.restore(spans)
        while len(eng.R[0])<min(requested,eng.max_e(0)):
            proposed=eng.grow(0)
            if proposed is None:break
            eng.set_block(0,proposed)
        price,_=eng.price()
        row=dict(requested_codim=requested,actual_codim=eng.codim,price=int(price),
                 proxy_total=an.infra+int(price),parent_toffoli=244,candidate_lines=eng.nlines,
                 line_capacity_reached=eng.nlines==engine.MAXLINES,extracted=False)
        report['rows'].append(row);save();print(json.dumps(row),flush=True)
        if an.infra+price<244:
            try:prods=eng.plan(tries=4)
            except RuntimeError as exc:row['extraction_error']=str(exc)
            else:
                text,stats=core.emit(an,prods)
                ok,reason=replay.check_ops(replay._ops_from_text(text),batches,0,domain,nq=256);assert ok,reason
                row.update(extracted=True,exact_unbounded_replay=True,unbounded_emitted=stats,
                           cap_compliant=stats['qubits']<=128)
                (root/f'codim{requested}.kmx').write_text(text)
            save()
    report['status']='complete';save()


def main():
    root=Path('tmp/exp313_structured')
    if '--worker' in sys.argv:worker(root);return
    root.mkdir(exist_ok=False)
    env={**os.environ,'OPENBLAS_NUM_THREADS':'1','C2_ENGX':'1','NUMBA_CACHE_DIR':str((root/'numba_cache').resolve())}
    env.pop('C2_LINECAP',None)
    with (root/'stdout.log').open('w') as out,(root/'stderr.log').open('w') as err:
        try:
            result=subprocess.run([sys.executable,'-u',str(Path(__file__).resolve()),'--worker'],env=env,stdout=out,stderr=err,timeout=180)
            status=dict(state='exited',exit_code=result.returncode)
        except subprocess.TimeoutExpired:status=dict(state='time_budget',seconds=180)
    (root/'process.json').write_text(json.dumps(status,indent=2)+'\n');print(json.dumps(status))


if __name__=='__main__':main()
