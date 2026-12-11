"""Receipt checks for exp-168."""
from __future__ import annotations
import hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'evals/2026-12-12-exp168-apache5348.json'
def main():
    d=json.loads(DATA.read_text(encoding='utf-8'))
    assert d['submission']['ref']==59718230
    assert d['archive']['members']==18 and d['archive']['testzip']=='PASS'
    assert len(d['archive']['sha256'])==hashlib.sha256().digest_size*2
    assert d['components']['dqi']['value_errors']==0 and d['components']['dqi']['phase_errors']==0
    assert d['components']['dqi']['score'] < 305026837208.251
    print('exp-168 receipt: PASS')
if __name__=='__main__': main()
