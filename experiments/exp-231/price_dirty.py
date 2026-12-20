"""Price literal extra copies of CCX targets when borrowing InvSqrt scratch."""
from pathlib import Path
import sys
import json
from collections import Counter
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'exp-225'))
from affine import load,simulate


def screen(archive,n=65536,seed=231):
    rng = np.random.default_rng(seed)
    xs = rng.integers(1,3133453,n)
    counts = {q:Counter() for q in range(22,36)}
    for idx,op,w,q,full,mask,value in simulate(load(archive),xs,rng):
        for wire in w:
            if wire in counts:
                role = 'target' if op=='CCX' and wire==w[-1] else 'other'
                counts[wire][role] += mask.bit_count()/n
    baseline = 60049.04091136321
    mean = baseline/36
    allowance = baseline/35-mean
    charged = counts[35]['target']
    return dict(samples=n,seed=seed,uniform_inputs=True,mean_gate_uses=counts,
                baseline_cost=baseline,extra_gate_allowance=allowance,
                q35_extra_target_copies=charged,
                q35_ledger_cost=35*(mean+charged),
                q35_ledger_portfolio_score=33.64876*(baseline/(35*(mean+charged)))**(1/3))


if __name__=='__main__':
    print(json.dumps(screen(sys.argv[1]),indent=2))
