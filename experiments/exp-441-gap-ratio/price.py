"""Find the most expensive reachable sequence of long-gap corrections."""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent


def price(cost, cap):
    # A free next symbol can force either zero or nonzero discrepancy.
    # No growth leaves the old length and increments the shift.
    paths = {(0, 1): (0, [], [])}
    for i in range(70):
        nxt = {}
        for (length, shift), (total, pivots, gaps) in paths.items():
            j = i-shift+1-length
            if i % 2 == 0 and 2*length > i and j > 0 and shift >= 3:
                total += cost[shift]
                gaps = gaps + [[i, shift]]
            choices = [(length, shift+1, pivots)]
            if 2*length <= i and i+1-length <= cap:
                choices.append((i+1-length, 1, pivots+[i]))
            for l2, s2, history in choices:
                if (l2, s2) not in nxt or nxt[l2, s2][0] < total:
                    nxt[l2, s2] = (total, history, gaps)
        paths = nxt
    total, pivots, gaps = max(paths.values())
    return dict(cap=cap, extra_one_way=total, growth_indices=pivots, charged_pairs=gaps)


def witness(cost):
    from gap import bm, field
    # Equal amplitudes on the 35th roots of unity.
    points = []
    for x in range(1, 4096):
        value = 1
        for _ in range(35):
            value = field.mul(value, x)
        if value == 1:
            points.append(x)
    assert len(points) == 35
    row = [0]*70
    for x in points:
        v = 1
        for i in range(70):
            row[i] ^= v
            v = field.mul(v, x)
    states = bm.bm_prefix_states(row, field)
    gaps = []
    for n in range(0, 70, 2):
        st = states[n]
        s, length = st.shift, st.linear_complexity
        if 2*length > n and n-s+1 > length and s >= 3:
            gaps.append([n, s])
    return dict(points=len(points), nonzero_moments=[i for i,v in enumerate(row) if v],
                complexity=states[-1].linear_complexity, charged_pairs=gaps,
                extra_one_way=sum(cost[s] for _,s in gaps))


if __name__ == "__main__":
    steps = json.loads((OUT / "fast.json").read_text())["steps"]
    direct = json.loads((OUT / "result.json").read_text())["steps"]
    if [(x["shift"], x["direct"]) for x in steps] != [(x["shift"], x["gates"]) for x in direct]:
        raise ValueError("inconsistent direct cost")
    charges = {x["shift"]: x["gates"] for x in steps}
    report = dict(bounds=[price(charges, cap) for cap in (35, 70)], witness=witness(charges))
    print(report)
    (OUT / "budget.json").write_text(json.dumps(report, indent=2) + "\n")
