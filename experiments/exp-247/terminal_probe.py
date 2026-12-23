"""Conservatively identify products feeding only the sign-free first word bit."""
import io
import json
from pathlib import Path
import sys
import zipfile
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'exp-211'))
from loader_scan import trace_loader


def probe(archive):
    records = []
    with zipfile.ZipFile(archive) as z:
        p = dict(np.load(io.BytesIO(z.read('dfthcsos/submission.npz'))))
        for slot in (0,1):
            gates,_,_,_,_ = trace_loader(z,slot,p['angle_words'],np.zeros_like(p['angle_words'],dtype=bool))
            effects = [1<<i for i in range(128)]
            candidates = []
            for i in reversed(range(len(gates))):
                op,t,a,b = gates[i]
                if op=='CCX':
                    if effects[t]==1<<17: candidates.append(i)
                    effects[a] ^= 1<<(128+2*i)
                    effects[b] ^= 1<<(129+2*i)
                elif op=='CX': effects[a] ^= effects[t]
                elif op=='HMR': effects[t] = 0
            records.append(dict(slot=slot,pure_first_word_msb_candidates=candidates))
    return dict(method='Conservative exp211 terminal data-effect masks; phases ignored; no edits',slots=records)


if __name__=='__main__': print(json.dumps(probe(sys.argv[1]),indent=2))
