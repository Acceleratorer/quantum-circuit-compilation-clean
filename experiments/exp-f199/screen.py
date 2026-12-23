"""Measure formal high-product demand across straight-line schedule cuts."""
from pathlib import Path
import sys
import json
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'exp-f197'))
from inspect_cache import parse, m, base


def pressure(gates, order):
    mask = 0
    need = []
    for i,j in enumerate(order):
        if gates[j][-1] >= 46:
            mask |= 1 << (j+47)
        future = [v & mask for k in order[i+1:] for v in gates[k][1:3]]
        need.append(len(base.factor(future)))
    return dict(peak=max(need), cuts_over_78=sum(r>78 for r in need),
                excess=sum(max(0,r-78) for r in need))


def screen(rows):
    g,_ = parse(rows)
    order = list(range(1,len(g)))
    ids = [j for j in order if g[j][-1]>=46]
    outputs = [j for j in order if g[j][-1]<46]
    earliest = []
    waiting = outputs.copy()
    for j in ids:
        earliest.append(j)
        for k in waiting.copy():
            if (g[k][1] | g[k][2]).bit_length() <= j+48:
                earliest.append(k)
                waiting.remove(k)
    assert not waiting
    return dict(public=pressure(g,order), early=pressure(g,earliest),
                high_only=pressure(g,ids), high_products=len(ids), output_products=len(outputs))


if __name__ == '__main__':
    family = m.load()
    stats = {k:screen(family[k]) for k in (1,5,7,11)}
    print(stats)
    (HERE/'results.json').write_text(json.dumps(stats,indent=2)+'\n')
