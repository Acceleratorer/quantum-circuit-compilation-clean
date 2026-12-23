"""Whitelist-only Chemistry receipt refresh; no notebook or circuit execution."""
from datetime import datetime,timezone
from pathlib import Path
import hashlib
import json
import math

SOURCES=[
    ('ozertuu_j5_20261222','ozertuu/qcc-j5-chemistry-loaders-deeper-lookup-plans','2026-12-22T01:09:22.727000','dfthcsos_cost_after'),
    ('kozy_chem_20261222','kozykappa/vqcc-33-684990000067-lb-chemistry-fit','2026-12-22T02:33:05.150000','new_cost'),
    ('hitoshi_chem_20261222','hitoshiashida/how-to-hit-33-68499-chemistry-fit','2026-12-22T03:31:13.300000','new_cost'),
]
BASELINE_COST=244109870.41215408
BASELINE_SCORE=33.68499


def main():
    root=Path('tmp/exp297');assert not root.exists();root.mkdir()
    rows=[]
    for folder,slug,last_run,key in SOURCES:
        parent=Path('tmp/public_safe_refresh')/folder
        receipt=parent/'results.json';source=json.loads(receipt.read_text(encoding='utf-8-sig'))
        cost=source[key]
        assert isinstance(cost,(int,float)) and math.isfinite(cost) and cost>0
        gain=BASELINE_SCORE*((BASELINE_COST/cost)**(1/3)-1)
        row=dict(notebook=slug,url='https://www.kaggle.com/code/'+slug,last_run_utc=last_run,
                 notebook_version=None,receipt_sha256=hashlib.sha256(receipt.read_bytes()).hexdigest(),
                 upstream_claimed_chemistry_cost=cost,component_cost_gain=BASELINE_COST-cost,
                 conditional_aggregate_gain=gain,projection_not_kaggle_measurement=True,
                 below_half_display_unit=abs(gain)<.000005,
                 license_file_hashes={name:hashlib.sha256((parent/name).read_bytes()).hexdigest()
                                      for name in ('LICENSE','NOTICE') if (parent/name).is_file()},
                 archive_downloaded=False,notebook_code_downloaded_or_executed=False,notebook_log_inspected=False)
        # Only Chemistry metrics are retained; other problem-family fields are not inspected.
        if 'metrics_after' in source:
            allowed=('error_1','error_2','Lambda','E_SOS','E_gap','lambda_eff','gap_in_domain')
            row['upstream_claimed_chemistry_metrics']={k:source['metrics_after'][k] for k in allowed if k in source['metrics_after']}
        rows.append(row)
    report=dict(observed_utc=datetime.now(timezone.utc).isoformat(),baseline_chemistry_cost=BASELINE_COST,
                baseline_displayed_score=BASELINE_SCORE,sources=rows,
                all_gains_below_half_display_unit=all(r['below_half_display_unit'] for r in rows),
                scope='Three downloaded public Chemistry JSON receipts only. Costs are upstream claims, '
                      'not independently verified candidates. No archive/code execution, integration or submission.')
    (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report),flush=True)


if __name__=='__main__':main()
