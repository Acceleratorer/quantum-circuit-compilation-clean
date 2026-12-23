"""Exp-280 InvSqrt scheduler with atomic per-shard prefix checkpoints."""
import argparse
from fractions import Fraction
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys

import kickmix as km


def digest_bytes(data):
    return hashlib.sha256(data).hexdigest()


def fingerprint(value):
    return digest_bytes(json.dumps(value,sort_keys=True,separators=(',',':')).encode())


def write_json(path, value):
    path=Path(path)
    temporary=path.with_suffix(path.suffix+'.tmp')
    temporary.write_text(json.dumps(value,indent=2)+'\n')
    os.replace(temporary,path)


def load_official(settings):
    path=Path(settings['verifier'])
    assert digest_bytes(path.read_bytes())==settings['verifier_sha256'],'Verifier changed'
    assert digest_bytes(Path(settings['circuit']).read_bytes())==settings['file_sha256'],'Circuit file changed'
    assert digest_bytes(Path(__file__).read_bytes())==settings['runner_sha256'],'Runner changed'
    spec=importlib.util.spec_from_file_location('exp280_official_invsqrt',path)
    module=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=module
    spec.loader.exec_module(module)
    circuit=km.Circuit.from_file(settings['circuit'],format='kmb')
    assert module._circuit_sha256(circuit)==settings['circuit_sha256'],'Circuit serialization mismatch'
    return module,circuit


def verify(module,circuit,settings):
    spec=module.ProblemSpecInvSqrt(**{**settings['spec'],'beta':Fraction(settings['spec']['beta'])})
    return module.verify(circuit,spec,seed=settings['seed'],salt=settings['salt'],
                         batch_size=settings['batch_size'],max_workers=1)


class ShardDone(Exception):
    def __init__(self, payload):
        self.payload=payload


def checkpoint_rows(fn,tasks,settings,shard,workers,path):
    header=dict(kind='raw_chunk_results',settings_sha256=fingerprint(settings),
                task_sha256=fingerprint(tasks),task_count=len(tasks),shard=shard,workers=workers)
    rows=[]
    if Path(path).exists():
        saved=json.loads(Path(path).read_text())
        assert all(saved.get(k)==v for k,v in header.items()),'Checkpoint header mismatch'
        rows=saved['rows']
        expected=list(range(shard,len(tasks),workers))
        assert len(rows)<=len(expected) and [r[0] for r in rows]==expected[:len(rows)],'Invalid checkpoint prefix'
        for _,result in rows:
            assert len(result)==5 and len(result[1])==2
            assert all(type(result[j]) is int and result[j]>=0 for j in (0,2,3,4))
            assert math.isfinite(result[1][0]) and type(result[1][1]) is int
    for i in list(range(shard,len(tasks),workers))[len(rows):]:
        rows.append([i,fn(tasks[i])])
        if len(rows)%32==0:write_json(path,{**header,'rows':rows})
    write_json(path,{**header,'rows':rows})
    return {**header,'rows':rows}


def child(settings_path,shard,workers,output):
    settings=json.loads(Path(settings_path).read_text())
    module,circuit=load_official(settings)

    def schedule(fn,tasks,max_workers):
        checkpoint=Path(output).with_suffix('.checkpoint.json')
        raise ShardDone(checkpoint_rows(fn,tasks,settings,shard,workers,checkpoint))

    module._run_parallel=schedule
    try:
        verify(module,circuit,settings)
    except ShardDone as done:
        write_json(output,done.payload)
    else:
        raise AssertionError('Shard reached official aggregation')


def merge_payloads(payloads,settings,tasks,workers):
    assert len(payloads)==workers
    gathered={}
    seen_shards=set()
    for payload in payloads:
        assert payload['kind']=='raw_chunk_results'
        assert payload['settings_sha256']==fingerprint(settings),'Settings mismatch'
        assert payload['task_sha256']==fingerprint(tasks),'Task mismatch'
        assert payload['task_count']==len(tasks)
        assert payload['workers']==workers
        shard=payload['shard']
        assert type(shard) is int and 0<=shard<workers and shard not in seen_shards
        seen_shards.add(shard)
        indices=[row[0] for row in payload['rows']]
        assert indices==list(range(shard,len(tasks),workers)),'Incomplete or reordered shard'
        for index,result in payload['rows']:
            assert index not in gathered,'Duplicate task'
            assert len(result)==5 and len(result[1])==2
            assert type(result[0]) is int and all(type(result[j]) is int for j in (2,3,4))
            assert all(result[j]>=0 for j in (0,2,3,4))
            assert math.isfinite(result[1][0]) and type(result[1][1]) is int
            gathered[index]=(result[0],tuple(result[1]),*result[2:])
    assert sorted(gathered)==list(range(len(tasks))),'Missing task coverage'
    return [gathered[i] for i in range(len(tasks))]


def parallel(settings,workers,job_dir,checkpoint_from=None):
    assert type(workers) is int and workers>0
    job_dir=Path(job_dir).resolve()
    job_dir.mkdir(parents=True,exist_ok=False)
    if checkpoint_from is not None:
        previous=Path(checkpoint_from)
        assert json.loads((previous/'settings.json').read_text())==settings,'Resume settings changed'
        old_manifest=json.loads((previous/'manifest.json').read_text())
        assert old_manifest['workers']==workers and old_manifest['settings_sha256']==fingerprint(settings)
        for shard in range(workers):
            source=previous/f'shard-{shard}.checkpoint.json'
            if source.exists():shutil.copyfile(source,job_dir/source.name)
    settings_path=job_dir/'settings.json'
    write_json(settings_path,settings)
    manifest=dict(state='starting',workers=workers,settings_sha256=fingerprint(settings),
                  note='Own-job checkpoint only; no auto-resume or background service')
    write_json(job_dir/'manifest.json',manifest)
    module,circuit=load_official(settings)

    def schedule(fn,tasks,max_workers):
        processes=[]
        logs=[]
        try:
            for shard in range(workers):
                log=(job_dir/f'shard-{shard}.log').open('w')
                logs.append(log)
                command=[sys.executable,str(Path(__file__).resolve()),'_child',str(settings_path),
                         str(shard),str(workers),str(job_dir/f'shard-{shard}.json')]
                process=subprocess.Popen(command,stdout=log,stderr=subprocess.STDOUT,
                    creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
                processes.append(process)
            manifest.update(state='running',child_pids=[p.pid for p in processes],
                            task_count=len(tasks),task_sha256=fingerprint(tasks))
            write_json(job_dir/'manifest.json',manifest)
            exit_codes=[p.wait() for p in processes]
            failures=[(i,code) for i,code in enumerate(exit_codes) if code!=0]
            if failures:
                raise RuntimeError(f'Child verifier failure: {failures}; see shard logs')
            payloads=[json.loads((job_dir/f'shard-{i}.json').read_text()) for i in range(workers)]
            result=merge_payloads(payloads,settings,tasks,workers)
            manifest.update(state='chunks_complete',validated_task_count=len(result))
            write_json(job_dir/'manifest.json',manifest)
            return result
        finally:
            for process in processes:
                if process.poll() is None:
                    process.terminate()
            for process in processes:
                process.wait()
            for log in logs:
                log.close()

    module._run_parallel=schedule
    try:
        metrics=verify(module,circuit,settings)
    except BaseException:
        manifest['state']='failed'
        write_json(job_dir/'manifest.json',manifest)
        raise
    write_json(job_dir/'metrics.json',metrics)
    manifest['state']='complete'
    write_json(job_dir/'manifest.json',manifest)
    return metrics


DEFAULT_CIRCUIT_SHA='2dc42c7a14a29cb806efc456e1f0eee5ce9c2dc44d1471572c69fbb2ca1781a2'


def settings_for(circuit_path,verifier_path,max_x,salt,expected_circuit_sha=DEFAULT_CIRCUIT_SHA):
    assert len(expected_circuit_sha)==64 and all(c in '0123456789abcdef' for c in expected_circuit_sha),'Invalid expected circuit SHA-256'
    settings=dict(circuit=str(Path(circuit_path).resolve()),verifier=str(Path(verifier_path).resolve()),
                  file_sha256=digest_bytes(Path(circuit_path).read_bytes()),
                  runner_sha256=digest_bytes(Path(__file__).read_bytes()),
                  verifier_sha256=digest_bytes(Path(verifier_path).read_bytes()),
                  circuit_sha256=expected_circuit_sha,
                  seed=None,salt=salt,batch_size=256,
                  spec=dict(width=22,max_x=max_x,beta='1',precision_bits=24,
                            shots_per_x=64,system_qubits=6540))
    load_official(settings)
    return settings


def main():
    if len(sys.argv)>1 and sys.argv[1]=='_child':
        child(sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5])
        return
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=['bounded-test','run'])
    parser.add_argument('--circuit',required=True)
    parser.add_argument('--verifier',required=True)
    parser.add_argument('--output',required=True)
    parser.add_argument('--max-x',required=True,type=int)
    parser.add_argument('--salt',default='')
    parser.add_argument('--expected-circuit-sha',default=DEFAULT_CIRCUIT_SHA)
    parser.add_argument('--alternate-salt',default='exp280-alternate')
    parser.add_argument('--workers',default=2,type=int)
    parser.add_argument('--checkpoint-from',help='Read immutable prefix snapshots into a fresh output directory')
    args=parser.parse_args()
    if args.mode=='run':
        settings=settings_for(args.circuit,args.verifier,args.max_x,args.salt,args.expected_circuit_sha)
        print(json.dumps(parallel(settings,args.workers,args.output,args.checkpoint_from)))
        return
    assert args.max_x==19600 and args.workers==2,'Bounded test requires max_x=19600, two workers'
    assert args.checkpoint_from is None
    output=Path(args.output)
    output.mkdir(parents=True,exist_ok=False)
    rows=[]
    for label,salt in [('default',''),('alternate',args.alternate_salt)]:
        settings=settings_for(args.circuit,args.verifier,args.max_x,salt,args.expected_circuit_sha)
        module,circuit=load_official(settings)
        sequential=verify(module,circuit,settings)
        write_json(output/f'{label}-sequential.json',sequential)
        sharded=parallel(settings,2,output/f'{label}-parallel')
        assert sequential==sharded, f'Entire official metrics differ for {label}'
        rows.append(dict(salt=salt,exact_entire_metrics_equal=True,metrics=sequential))
        write_json(output/'comparison.json',rows)
        print(json.dumps(dict(stage=label,exact_entire_metrics_equal=True)),flush=True)


if __name__=='__main__':
    main()
