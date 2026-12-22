"""Replace only InvSqrt after both independent local standard full checks."""
import hashlib
import json
import math
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'exp-249'))
from build import build,file_hash

INV='bb1ada0be6aba3b8a9d0e46f0378a7fd3b7a08632ccd810533e140f3e5f9f61c'
BASE='198d2fa4cd96fed6bd827b405b25834bb176243086570a158875b8a886528639'
UPSTREAM='2a5e4840c1cfe0edb45e65e5e938ab0ab3fbed492c784226abcd06fba29a747e'
LICENSE='cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30'
NOTICE='a9128e3c3549b6b5ece09360e2901f4d74f7305dcb825c7aa0787921684ba1be'
VERIFIER='ddef520dec6b68d1cf0a6f328ddd36d79eb84570b9192cf3f7acaf073f06733a'
BASE_COST=59855.503683208815


def fingerprint(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def check_receipt(receipt,shots):
    assert receipt['status']=='PASS' and receipt['circuit_sha256']==INV
    assert type(receipt['verified_shots']) is int and receipt['verified_shots']==shots
    score=receipt['score']
    assert isinstance(score,(int,float)) and not isinstance(score,bool) and math.isfinite(score) and 0<score<BASE_COST
    assert receipt['num_qubits']==36
    assert math.isclose(score,36*receipt['toffoli_equivalent'],rel_tol=1e-12)
    error=receipt['worst_error_over_tolerance']
    assert math.isfinite(error) and 0<=error<=1


def validate(root,upstream):
    assert file_hash(root/'inputs/invsqrt.kmb')==INV
    assert file_hash(upstream/'submission.zip')==UPSTREAM
    assert file_hash(upstream/'LICENSE')==LICENSE and file_hash(upstream/'NOTICE')==NOTICE
    source=json.loads((root/'source.json').read_text())
    assert source['notebook']=='maoxin123/qcc-33-795-open-challenge-falsification-ledger'
    assert source['archive_sha256']==UPSTREAM and source['members']['invsqrt.kmb']==INV
    meta=json.loads((root/'license_metadata.json').read_text())
    assert any('Apache License, Version 2.0' in line for line in meta['license_lines'])
    for name,shots in [('invsqrt_smoke',1254400),('smoke_alternate',1254400),('all_x_one_shot',3133452)]:
        check_receipt(json.loads((root/f'{name}.json').read_text()),shots)
        assert (root/f'{name}.log').stat().st_size==0
    comparison=json.loads((root/'scheduler_comparison/comparison.json').read_text())
    assert len(comparison)==2 and [row['salt'] for row in comparison]==['','exp302-independent']
    assert (root/'scheduler_comparison.log').stat().st_size==0
    for row,variant,receipt_name in zip(comparison,('default','alternate'),('invsqrt_smoke','smoke_alternate')):
        assert row['exact_entire_metrics_equal'] is True
        check_receipt(row['metrics'],1254400)
        assert row['metrics']==json.loads((root/f'{receipt_name}.json').read_text())
        bounded=root/'scheduler_comparison'/f'{variant}-parallel'
        manifest=json.loads((bounded/'manifest.json').read_text())
        settings=json.loads((bounded/'settings.json').read_text())
        assert manifest['state']=='complete' and manifest['workers']==2
        assert manifest['validated_task_count']==manifest['task_count']==77
        assert manifest['settings_sha256']==fingerprint(settings)
        assert settings['circuit_sha256']==settings['file_sha256']==INV
        assert settings['salt']==row['salt'] and settings['verifier_sha256']==VERIFIER
        assert file_hash('tmp/github_publish/experiments/exp-280/windows_runner.py')==settings['runner_sha256']
        assert json.loads((bounded/'metrics.json').read_text())==row['metrics']
        assert all((bounded/f'shard-{i}.log').stat().st_size==0 for i in range(2))
    full=[]
    for variant,salt in [('default',''),('alternate','exp302-independent')]:
        receipt=json.loads((root/f'full_{variant}.json').read_text())
        check_receipt(receipt,200540928)
        assert (root/f'full_{variant}.log').stat().st_size==0
        job=root/'full_jobs'/variant
        manifest=json.loads((job/'manifest.json').read_text())
        settings=json.loads((job/'settings.json').read_text())
        assert manifest['state']=='complete' and manifest['workers']==4
        assert manifest['validated_task_count']==manifest['task_count']==12241
        assert manifest['settings_sha256']==fingerprint(settings)
        assert settings['file_sha256']==settings['circuit_sha256']==INV
        assert settings['salt']==salt and settings['seed'] is None and settings['batch_size']==256
        assert settings['spec']==dict(width=22,max_x=3133452,beta='1',precision_bits=24,shots_per_x=64,system_qubits=6540)
        assert settings['verifier_sha256']==VERIFIER and file_hash(settings['verifier'])==VERIFIER
        assert file_hash('tmp/github_publish/experiments/exp-280/windows_runner.py')==settings['runner_sha256']
        assert json.loads((job/'metrics.json').read_text())==receipt
        indices=[]
        for shard in range(4):
            payload=json.loads((job/f'shard-{shard}.json').read_text())
            assert payload['settings_sha256']==manifest['settings_sha256']
            assert payload['task_sha256']==manifest['task_sha256'] and payload['task_count']==12241
            assert payload['shard']==shard and payload['workers']==4
            ids=[row[0] for row in payload['rows']]
            assert ids==list(range(shard,12241,4))
            indices+=ids
            assert (job/f'shard-{shard}.log').stat().st_size==0
        assert sorted(indices)==list(range(12241))
        full.append(dict(variant=variant,verified_shots=receipt['verified_shots'],cost=receipt['score'],
                         unique_tasks=len(indices),settings_sha256=manifest['settings_sha256']))
    return dict(independent_local_full_runs=full,candidate_sha256=INV,source_archive_sha256=UPSTREAM,
                source_notebook=source['notebook'],license='Apache-2.0',only_replacement='invsqrt.kmb',
                preserved_other_members=17)


def main():
    root=Path('tmp/exp302');upstream=Path('tmp/public_safe_refresh/maoxin_20261222')
    validation=validate(root,upstream)
    (root/'prebuild_validation.json').write_text(json.dumps(validation,indent=2)+'\n')
    receipts=root/'receipts';receipts.mkdir(exist_ok=True)
    for variant in ('default','alternate'):
        data=(root/f'full_{variant}.json').read_bytes();dest=receipts/f'{variant}.json'
        if dest.exists():assert dest.read_bytes()==data
        else:dest.write_bytes(data)
    build('tmp/exp287/submission.zip',root/'inputs/invsqrt.kmb',receipts,root/'submission.zip','local',
          base_sha=BASE,inv_sha=INV,base_inv_cost=BASE_COST,baseline_score=33.68499)
    path=root/'archive_audit.json';audit=json.loads(path.read_text())
    audit.update(validation,source_last_run_utc='2026-12-22T04:54:25.397000',
                 license_file_sha256=LICENSE,notice_file_sha256=NOTICE,
                 notebook_version=None,notebook_code_executed=False,notebook_algorithm_content_inspected=False,
                 all_x_one_shot_pass=True,limited_two_salts_64shots_pass=True,
                 full_local_200540928_shots_each=True)
    path.write_text(json.dumps(audit,indent=2)+'\n')


if __name__=='__main__':main()
