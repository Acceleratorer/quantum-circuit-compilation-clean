"""Bind the new public InvSqrt inventory, payloads and completed limited checks."""
import hashlib
import json
import math
from pathlib import Path


def read(path):return json.loads(path.read_text())


def main():
    root=Path('tmp/exp311');inventory=read(root/'inventory.json');screen=read(root/'screen.json')
    assert len(inventory['sources'])==4 and all(r['all_pages_read'] for r in inventory['sources'])
    assert all(r['status']=='KernelWorkerStatus.COMPLETE' for r in inventory['sources'])
    reference=read(Path('tmp/exp306/wellkilo_v11/smoke.json'));rows=[]
    assert reference['status']=='PASS' and reference['verified_shots']==1254400
    for row in screen['sources']:
        folder=root/'inputs'/row['label'];path=folder/'invsqrt.kmb'
        assert hashlib.sha256(path.read_bytes()).hexdigest()==row['invsqrt_sha256']
        if row['label']=='audited':
            previous=read(Path('tmp/exp306/kozy_q33/smoke.json'))
            assert previous['circuit_sha256']==row['invsqrt_sha256']
            rows.append({**row,'duplicate_of':'exp306/kozy_q33','native_check_repeated':False});continue
        metrics=read(folder/'smoke.json')
        assert metrics['status']=='PASS' and metrics['verified_shots']==1254400
        assert metrics['circuit_sha256']==row['invsqrt_sha256'] and metrics['num_qubits']==row['qubits']
        assert (folder/'smoke.log').stat().st_size==0 and math.isfinite(metrics['score'])
        assert 0<=metrics['worst_error_over_tolerance']<=1
        whole=read(folder/'all_x_one_shot.json')
        assert whole['status']=='PASS' and whole['verified_shots']==3133452 and whole['circuit_sha256']==row['invsqrt_sha256']
        assert (folder/'all_x_one_shot.log').stat().st_size==0
        rows.append({**row,'limited_native_cost':metrics['score'],'lower_than_v11_in_limited_check':metrics['score']<reference['score'],
                     'all_x_one_shot_cost':whole['score'],'all_x_one_shot_pass':True,
                     'full_domain_64shot_checked':False,'adopted':False})
    record=dict(reference_limited_cost=reference['score'],sources=rows,
                scope='Completed limited64shot and full-domain1shot checks. Neither is a full-domain64shot proof. No exhaustive frontier or general width claim.')
    (root/'checked_screen.json').write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps(record))


if __name__=='__main__':main()
