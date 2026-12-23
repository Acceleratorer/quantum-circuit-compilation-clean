"""Compare the last switch test with full enumeration of three-bit completions."""
from itertools import product
from random import Random
from last import right
from search import rank


def brute(V,edges,w):
    ans = set()
    def dist(a,b):
        return rank(x^y for x,y in zip(a,b))
    ranks = [dist(V[i],V[j]) for i,j,_ in edges]
    options = [[a+list(t) for t in product(range(1<<w),repeat=w-len(a))] for a in V]
    for maps in product(*options):
        if any(dist(maps[i],maps[j])!=r for (i,j,_),r in zip(edges,ranks)):
            continue
        for u in range(1,1<<w):
            for v in range(1,1<<w):
                if (u&v).bit_count()%2:
                    continue
                for (i,j,split),r in zip(edges,ranks):
                    if not split:
                        continue
                    delta = 0
                    for k,x in enumerate(maps[i]):
                        if u>>k&1:
                            delta ^= x
                    moved = [x^(delta if v>>k&1 else 0) for k,x in enumerate(maps[i])]
                    if dist(moved,maps[j])!=r-1:
                        break
                else:
                    ans.add((u,v))
    return ans


def run():
    rng = Random(224)
    hits = 0
    for trial in range(120):
        V = [[rng.randrange(8) for _ in range(k)] for k in (1,2,3,3)]
        cut = rng.randrange(1,8)
        edges = [(i,j,((cut>>i)^(cut>>j))&1) for i in range(4) for j in range(i+1,4)
                 if rng.randrange(3)]
        if not any(e[2] for e in edges):
            edges.append((0,3,1))
        expected = brute(V,edges,3)
        actual = {(u,v) for v,us in right(V,edges,3) for u in range(8) if us>>u&1}
        assert actual==expected,(trial,actual,expected)
        hits += bool(actual)
    print(hits,120-hits)


if __name__=="__main__":
    run()
