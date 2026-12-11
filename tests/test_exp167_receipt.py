"""Receipt checks for exp-167."""
from __future__ import annotations
import hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'evals/2026-12-12-exp167-jazivxt-dqi.json'
def main():
    d=json.loads(DATA.read_text(encoding='utf-8'))
    assert d['submission']['ref']==59715160
    assert d['submission']['status']=='SubmissionStatus.COMPLETE'
    assert d['submission']['public_score']==33.58068
    assert d['archive']['members']==18 and d['archive']['testzip']=='PASS'
    assert len(d['archive']['sha256'])==hashlib.sha256().digest_size*2
    assert d['components']['dqi']['value_errors']==0 and d['components']['dqi']['phase_errors']==0
    assert d['leaderboard']['best_account_submission_ref']==59708689
    assert d['leaderboard']['best_account_public_score'] > d['submission']['public_score']
    print('exp-167 receipt: PASS')
if __name__=='__main__': main()
