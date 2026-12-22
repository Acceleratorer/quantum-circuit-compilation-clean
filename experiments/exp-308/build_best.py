"""Build the V11 InvSqrt-only replacement after independent full verification."""
import json
import math
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'exp-249'))
from build import build,file_hash
sys.path.insert(0,str(HERE.parent/'exp-307'))
import checkpoint_runner as runner

INV='3366a5da95bb4a8001f0c694056252d2ff05eb66c43d5482131431588d046b0a'
BASE='198d2fa4cd96fed6bd827b405b25834bb176243086570a158875b8a886528639'
UPSTREAM='6bd03794a60f8943fa0c405b73daf65795ad71ccb4dc362432397b056cab96f0'
RUNNER='137aa2fe3b1a342e4812dada26876164c80d76dc20eb6a15bb30dbeb46b837e2'
VERIFIER='ddef520dec6b68d1cf0a6f328ddd36d79eb84570b9192cf3f7acaf073f06733a'
BASE_COST=59855.503683208815


def read(path):return json.loads(Path(path).read_text())


def check_receipt(receipt,shots):
    assert receipt['status']=='PASS' and receipt['circuit_sha256']==INV
    assert type(receipt['verified_shots']) is int and receipt['verified_shots']==shots
    cost=receipt['score'];error=receipt['worst_error_over_tolerance']
    assert type(cost) in (int,float) and math.isfinite(cost) and 0<cost<BASE_COST
    assert receipt['num_qubits']==36 and math.isclose(cost,36*receipt['toffoli_equivalent'],rel_tol=1e-12)
    assert type(error) in (int,float) and math.isfinite(error) and 0<=error<=1


def verify_job(job,receipt,salt,max_x,shots,tasks):
    settings=read(job/'settings.json');manifest=read(job/'manifest.json')
    check_receipt(receipt,shots)
    assert settings['runner_sha256']==RUNNER and file_hash(Path(runner.__file__))==RUNNER
    assert settings['verifier_sha256']==VERIFIER and file_hash(settings['verifier'])==VERIFIER
    assert settings['file_sha256']==settings['circuit_sha256']==INV
    assert settings['spec']==dict(width=22,max_x=max_x,beta='1',precision_bits=24,shots_per_x=64,system_qubits=6540)
    assert settings['salt']==salt and settings['seed'] is None and settings['batch_size']==256
    assert manifest['settings_sha256']==runner.fingerprint(settings)
    assert manifest['state']=='complete' and manifest['workers']==2
    assert manifest['task_count']==manifest['validated_task_count']==tasks
    assert read(job/'metrics.json')==receipt
    payloads=[read(job/f'shard-{i}.json') for i in range(2)]
    assert all((job/f'shard-{i}.log').stat().st_size==0 for i in range(2))
    # Reconstruct expected tasks with the pinned, unmodified official verifier.
    # Its original aggregation consumes only validated complete raw results.
    official,circuit=runner.load_official(settings)
    def aggregate(fn,expected,max_workers):
        assert len(expected)==tasks and runner.fingerprint(expected)==manifest['task_sha256']
        return runner.merge_payloads(payloads,settings,expected,2)
    official._run_parallel=aggregate
    assert runner.verify(official,circuit,settings)==receipt
    return dict(salt=salt,verified_shots=shots,unique_tasks=tasks,cost=receipt['score'],
                settings_sha256=manifest['settings_sha256'],raw_results_reaggregated=True)


def validate_limited():
    candidate=Path('tmp/exp306/wellkilo_v11');jobs=Path('tmp/exp307')
    assert file_hash(candidate/'invsqrt.kmb')==INV
    assert file_hash('tmp/public_safe_refresh/20261222_pm/wellkilo_v11/submission.zip')==UPSTREAM
    assert file_hash('tmp/exp287/submission.zip')==BASE
    for name,shots in [('smoke',1254400),('alternate',1254400),('all_x_one_shot',3133452)]:
        check_receipt(read(candidate/(name+'.json')),shots)
        assert (candidate/(name+'.log')).stat().st_size==0
    comparison=read(jobs/'bounded/comparison.json')
    assert len(comparison)==2 and [r['salt'] for r in comparison]==['','exp306-independent']
    for row,variant,name in zip(comparison,('default','alternate'),('smoke','alternate')):
        assert row['exact_entire_metrics_equal'] is True and row['metrics']==read(candidate/(name+'.json'))
        verify_job(jobs/'bounded'/f'{variant}-parallel',row['metrics'],row['salt'],19600,1254400,77)
    assert read(jobs/'resumed_default/metrics.json')==comparison[0]['metrics']
    verify_job(jobs/'resumed_default',comparison[0]['metrics'],'',19600,1254400,77)
    return dict(candidate_sha256=INV,source_archive_sha256=UPSTREAM,source_notebook='wellkilo/lb-33-82498-vqcc-v11-inverse-square-root',
                runner_sha256=RUNNER,verifier_sha256=VERIFIER,
                all_x_one_shot_pass=True,limited_two_salts_pass=True,bounded_scheduler_exact=True,
                native_checkpoint_reuse_exact=True,other_members_preserved_unchanged=17,
                source_notebook_title_is_not_our_score=True,explicit_license_declaration_found_by_narrow_screen=False)


def validate():
    validation=validate_limited();jobs=Path('tmp/exp307')
    full=[]
    for variant,salt in [('default',''),('alternate','exp306-independent')]:
        assert (jobs/f'full_{variant}.log').stat().st_size==0
        full.append(verify_job(jobs/f'full_{variant}',read(jobs/f'full_{variant}.json'),salt,3133452,200540928,12241))
    return {**validation,'full_local_checks':full}


def main():
    validation=validate()
    root=Path('tmp/exp308');receipts=root/'receipts';receipts.mkdir(parents=True,exist_ok=True)
    for variant in ('default','alternate'):
        data=Path(f'tmp/exp307/full_{variant}.json').read_bytes();dest=receipts/f'{variant}.json'
        if dest.exists():assert dest.read_bytes()==data
        else:dest.write_bytes(data)
    (root/'prebuild_validation.json').write_text(json.dumps(validation,indent=2)+'\n')
    build('tmp/exp287/submission.zip','tmp/exp306/wellkilo_v11/invsqrt.kmb',receipts,root/'submission.zip','local',
          base_sha=BASE,inv_sha=INV,base_inv_cost=BASE_COST,baseline_score=33.68499)
    path=root/'archive_audit.json';audit=read(path);audit.update(validation)
    path.write_text(json.dumps(audit,indent=2)+'\n')


if __name__=='__main__':main()
