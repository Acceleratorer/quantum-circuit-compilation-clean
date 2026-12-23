"""Compare quadratic AND costs with exhaustive four-variable synthesis."""
from itertools import combinations
from windows import multiply,quadratic_cost,scan


def test_cost():
    terms = [1<<a | 1<<b for a,b in combinations(range(4),2)]
    def code(p):
        return sum((x in p)<<i for i,x in enumerate(terms))
    products = set()
    for a in range(16):
        for b in range(16):
            p = multiply({1<<i for i in range(4) if a>>i&1},
                         {1<<i for i in range(4) if b>>i&1})
            products.add(code(p))
    costs = {0:0}
    for depth in range(1,3):
        for x in list(costs):
            for y in products:
                costs.setdefault(x^y,depth)
    assert len(costs)==64
    for p,expected in costs.items():
        assert quadratic_cost({t for i,t in enumerate(terms) if p>>i&1})==expected


def test_known_windows():
    joined = scan(['CCX q0 q1 q3','CCX q0 q2 q3'])
    assert joined['candidates'][0]['cost']==1
    independent = scan(['CCX q0 q1 q4','CCX q2 q3 q4'])
    assert independent['deficient'][0]['cost']==2
    assert not independent['candidates']
    canceled = scan(['CCX q0 q1 q3','CCX q0 q1 q3'])
    assert canceled['candidates'][0]['cost']==0
    assert not scan(['CCX q0 q1 q3','Z q3','CCX q0 q1 q3'])['candidates']
    assert not scan(['CCX q0 q1 q3 if b0','CCX q0 q1 q3 if b1'])['candidates']


if __name__=='__main__':
    test_cost()
    test_known_windows()
