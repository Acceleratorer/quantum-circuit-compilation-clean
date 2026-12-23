"""Record the authorized submission and completed-best score on the returned page."""
import csv
from datetime import datetime,timezone
import io
import json
from pathlib import Path
import subprocess
import sys


def parse_submissions_csv(text):
    lines=text.splitlines(keepends=True)
    index=next((i for i,line in enumerate(lines) if line.lstrip('\ufeff').startswith('ref,')),None)
    if index is None:raise ValueError('Kaggle CLI output contains no submissions CSV header')
    reader=csv.DictReader(io.StringIO(''.join(lines[index:]).lstrip('\ufeff')))
    if not {'ref','description','status','publicScore','date'}<=set(reader.fieldnames or []):
        raise ValueError('Unexpected submissions CSV columns')
    return list(reader)


def main():
    result=subprocess.run([sys.executable,'-X','utf8','-m','kaggle','competitions','submissions',
                           'google-verifiable-quantum-circuit-compilation','--csv'],capture_output=True,text=True,check=True)
    rows=parse_submissions_csv(result.stdout)
    selected=[row for row in rows if row.get('ref')=='60284485']
    assert len(selected)==1,'Expected exact accepted submission ref; never retry upload based on a missing observation'
    row=selected[0]
    assert row['description'].startswith('exp308: V11')
    completed=[r for r in rows if r.get('publicScore') and 'COMPLETE' in r.get('status','')]
    best=max(completed,key=lambda r:float(r['publicScore']))
    record=dict(observed_utc=datetime.now(timezone.utc).isoformat(),submission_ref=row['ref'],
                status=row['status'],public_score=row['publicScore'],submitted_utc=row['date'],
                best_completed_ref=best['ref'],best_completed_score=best['publicScore'],
                best_completed_scope='Returned CLI page; full leaderboard separately confirms team best')
    root=Path('tmp/exp308');root.mkdir(exist_ok=True)
    (root/'remote_status.json').write_text(json.dumps(record,indent=2)+'\n')
    with (root/'remote_observations.jsonl').open('a') as stream:stream.write(json.dumps(record)+'\n')
    print(json.dumps(record))


if __name__=='__main__':main()
