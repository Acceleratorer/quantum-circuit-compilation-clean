from random import Random
from closure import closure, relations, insert


def span(values):
    out = [0]
    for x in values:
        out += [v^x for v in out]
    return set(out)


def test_closure():
    rng = Random(219)
    for _ in range(200):
        n = 5
        selected = rng.choice([7,15,31,19])
        library = []
        for _ in range(6):
            pairs = [rng.randrange(1<<(2*n)) for _ in range(4)]
            library.append((rng.randrange(1<<n),(1<<n)-1,pairs))
        known = {0}
        while True:
            before = len(known)
            for a,_,pairs in library:
                if (a & selected) not in known:
                    continue
                for v in span(pairs):
                    if ((v>>n)&selected) in known and not (v&selected).bit_count()%2:
                        known |= {k^(v&selected) for k in known}
            if before==len(known):
                break
        assert 1<<closure(library,selected,n)==len(known)


def test_relations():
    rng = Random(19)
    for _ in range(40):
        n = 4
        xs = [1<<i for i in range(7)]
        for k in range(7,12):
            for j in range(7):
                xs[j] |= rng.randrange(2)<<k
        cols = xs[:3]+[0]*44+xs[3:]
        base = {}
        for i,x in enumerate(xs):
            insert(base,(x<<(2*n)) | ((1<<i)>>3))
        values = [0]
        for x in xs:
            values += [x^v for v in values]
        index = {x:j>>3 for j,x in enumerate(values)}
        for a in xs:
            expected = {(index[b]<<n)|index[a&b] for b in values if a&b in index}
            assert span(relations(a,cols,base,n))==expected


if __name__ == "__main__":
    test_closure()
    test_relations()
