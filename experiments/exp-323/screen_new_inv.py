"""Screen the new 33.91788 public InvSqrt artifact only."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'exp-315'))
from audit_invsqrt import VERIFIER_SHA, sha

NEW='f242c80292c007638618799191bfb8e65c37cb71a0f6ef260f69d51f8d13c660'


def main():
    root=Path('tmp/exp323');root.mkdir(exist_ok=False)
    artifacts=[]
    for label in ('lijian','youdai'):
        archive=Path(f'tmp/exp323_{label}/submission.zip')
        with zipfile.ZipFile(archive) as z:raw=z.read('invsqrt.kmb')
        assert hashlib.sha256(raw).hexdigest()==NEW
        p=root/f'{label}_invsqrt.kmb';p.write_bytes(raw);artifacts.append(dict(label=label,archive_sha256=sha(archive),invsqrt_sha256=NEW))
    source=root/'lijian_invsqrt.kmb';verifier=Path('tmp/competition_data_refresh/verifiers/invsqrt/verify_submission_invsqrt.py');assert sha(verifier)==VERIFIER_SHA
    out=root/'limited';out.mkdir()
    command=[sys.executable,'-X','utf8',str(verifier),str(source),'--max-x','19600','--shots-per-x','64','--max-workers','2']
    with (out/'metrics.json').open('w') as stdout,(out/'stderr.log').open('w') as stderr:result=subprocess.run(command,stdout=stdout,stderr=stderr,timeout=900)
    (out/'process.json').write_text(json.dumps(dict(command=command,exit_code=result.returncode),indent=2)+'\n');assert result.returncode==0
    metrics=json.loads((out/'metrics.json').read_text());assert metrics['status']=='PASS' and metrics['verified_shots']==1254400 and metrics['circuit_sha256']==NEW and (out/'stderr.log').stat().st_size==0
    current=json.loads(Path('tmp/exp315/limited/metrics.json').read_text())
    report=dict(status='PASS',artifacts=artifacts,new_sha256=NEW,new_metrics=metrics,current_sha256=current['circuit_sha256'],current_limited_cost=current['score'],new_limited_cost=metrics['score'],limited_cost_reduction=current['score']-metrics['score'],full_domain_checked=False,new_submission=False,scope='New public InvSqrt numerical member only; no DQI or other member inspected')
    (root/'screen.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))

if __name__=='__main__':main()
