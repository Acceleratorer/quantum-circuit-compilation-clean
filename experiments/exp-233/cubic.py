"""Contract AND windows while including nearby cubic phase operations."""
from pathlib import Path
import sys
import json

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'exp-232'))
from contract import load,screen
from check import check


if __name__=='__main__':
    records = screen(load(sys.argv[1]),allow_cubic=True,contextual=True)
    print(json.dumps(dict(
        detected=len(records),
        rejected=[{k:v for k,v in r.items() if k!='replacement'} for r in records if not isinstance(r['status'],dict)],
        qualified=[{k:v for k,v in r.items() if k!='replacement'} for r in records if isinstance(r['status'],dict)],
        improving=[r['start'] for r in records if isinstance(r['status'],dict) and r['status']['after']<r['status']['before']],
        checked=check(sys.argv[1],sys.argv[2],records)),indent=2))
