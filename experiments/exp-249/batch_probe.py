"""Small-domain throughput probe; its PASS is not full competition validation."""
import json
from pathlib import Path
import subprocess
import sys
import time
from build import file_hash,INV_SHA


def probe(verifier,candidate,output):
    assert file_hash(candidate)==INV_SHA
    root = Path(output)
    root.mkdir(parents=True,exist_ok=True)
    rows = []
    for batch in (256,12544):
        result_path = root/f'batch_{batch}.json'
        assert not result_path.exists(),'Preserve prior probe'
        argv = [sys.executable,'-u',verifier,candidate,'--max-workers','1',
                '--max-x','19600','--shots-per-x','64','--batch-size',str(batch)]
        started = time.perf_counter()
        with result_path.open('w') as stdout,(root/f'batch_{batch}.log').open('w') as stderr:
            completed = subprocess.run(argv,stdout=stdout,stderr=stderr,check=False)
        assert completed.returncode==0
        report = json.loads(result_path.read_text())
        assert report['status']=='PASS' and report['verified_shots']==1254400
        row = dict(batch_size=batch,seconds=time.perf_counter()-started,verified_shots=report['verified_shots'])
        rows.append(row)
        print(json.dumps(row),flush=True)
    result = dict(scope='Throughput probe only, not full validation',max_x=19600,
                  shots_per_x=64,runs=rows,speedup=rows[0]['seconds']/rows[1]['seconds'])
    (root/'summary.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__': probe(*sys.argv[1:])
