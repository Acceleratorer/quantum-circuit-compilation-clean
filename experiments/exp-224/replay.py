"""Check each exp-223 best prefix against the right-hand constraints."""
import json
from pathlib import Path
import sys
import random
import numpy as np

from last import screen,load,cp
from search import step,moves


def replay(archive,records):
    initial = load(archive)
    for idx,row in enumerate(json.loads(Path(records).read_text())):
        V = initial
        remaining = row["profile"].copy()
        for cut,u,v in row["best"]:
            remaining.remove(cut)
            V = step(V,list(cp).index(cut),u,v)
        counts = screen(V,remaining)
        x = np.array([remaining.count(c) for c in cp])
        left = sum(1 for _ in moves(V,x,random.Random(224)))
        print(json.dumps(dict(index=idx,prefix=row["best"],counts=counts,
                              total=sum(counts.values()),left=left)),flush=True)


if __name__=="__main__":
    replay(*sys.argv[1:])
