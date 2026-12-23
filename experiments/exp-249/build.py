"""Replace only InvSqrt with explicit provenance for two full PASS receipts."""
from copy import copy
import hashlib
import json
from pathlib import Path
import sys
import zipfile

BASE_SHA = '6799c3f521c5bc1722c8a225df00aefb31fc972390394cd2b6fa1fcc98c04ba1'
INV_SHA = '56938053beb580577bfbd63c43619f4cb80f5b9ed845e6838626166d17e809e5'
BASE_INV_COST = 60049.04091136321


def file_hash(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def stream_hash(stream):
    digest = hashlib.sha256()
    while chunk:=stream.read(1<<20): digest.update(chunk)
    return digest.hexdigest()


def build(base,candidate,receipts,output,provenance='local',smoke=None,*,
          base_sha=BASE_SHA,inv_sha=INV_SHA,base_inv_cost=BASE_INV_COST,baseline_score=33.64876):
    assert provenance in ('local','upstream')
    assert file_hash(base)==base_sha,'Unexpected retained archive'
    assert file_hash(candidate)==inv_sha,'Unexpected candidate circuit'
    receipts = Path(receipts)
    reports = {name:json.loads((receipts/f'{name}.json').read_text()) for name in ('default','alternate')}
    for report in reports.values():
        assert report['status']=='PASS'
        assert report['circuit_sha256']==inv_sha
        assert report['verified_shots']>=200540928
        assert report['score']<base_inv_cost
    smoke_report = None
    if provenance=='upstream':
        assert smoke is not None,'Require an independent local functional check'
        smoke_report = json.loads(Path(smoke).read_text())
        assert smoke_report['status']=='PASS' and smoke_report['circuit_sha256']==inv_sha
        assert smoke_report['verified_shots']>=1254400
    output = Path(output)
    assert not output.exists(),'Preserve existing archive'
    replacement = Path(candidate).read_bytes()
    before = {}
    with zipfile.ZipFile(base) as source:
        names = source.namelist()
        assert len(names)==len(set(names))==18 and 'invsqrt.kmb' in names
        with zipfile.ZipFile(output,'x') as dest:
            for item in source.infolist():
                assert not item.is_dir()
                with source.open(item) as stream: before[item.filename] = stream_hash(stream)
                target = copy(item)
                target.extra = b''
                if item.filename=='invsqrt.kmb':
                    target.file_size = len(replacement)
                    dest.writestr(target,replacement)
                else:
                    with source.open(item) as stream,dest.open(target,'w',force_zip64=item.file_size>2**31) as sink:
                        while chunk:=stream.read(1<<20): sink.write(chunk)
    after = {}
    with zipfile.ZipFile(output) as result:
        assert result.namelist()==names
        for name in names:
            with result.open(name) as stream: after[name] = stream_hash(stream)
    changed = [name for name in names if before[name]!=after[name]]
    assert changed==['invsqrt.kmb'] and after['invsqrt.kmb']==inv_sha
    worst = max(report['score'] for report in reports.values())
    audit = dict(baseline_archive_sha256=base_sha,archive_sha256=file_hash(output),
                 member_count=len(names),crc_checked_by_streaming=True,changed_members=changed,
                 unchanged_member_count=17,old_inv_sha256=before['invsqrt.kmb'],new_inv_sha256=inv_sha,
                 full_receipt_provenance=provenance,
                 full_receipt_costs={name:r['score'] for name,r in reports.items()},
                 local_functional_check_shots=smoke_report['verified_shots'] if smoke_report else None,
                 conservative_cost=worst,baseline_inv_cost=base_inv_cost,
                 baseline_displayed_score=float(baseline_score),prediction_is_not_kaggle_score=True,
                 member_hashes=after,
                 projected_score=float(baseline_score)*(base_inv_cost/worst)**(1/3))
    (output.parent/'archive_audit.json').write_text(json.dumps(audit,indent=2)+'\n')
    print(json.dumps(audit,indent=2))


if __name__=='__main__': build(*sys.argv[1:])
