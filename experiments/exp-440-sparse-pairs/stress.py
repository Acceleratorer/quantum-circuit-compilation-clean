"""Stress the optional shift-two correction on all embedded GF4 exceptions."""
from sparse import OUT, bm, check, choose, itertools, json, np, p


if __name__ == "__main__":
    root = next(x for x in range(4096) if p.FIELD.mul(x, x) ^ x ^ 1 == 0)
    alphabet = (0, 1, root, root ^ 1)
    rows, states = [], []
    for prefix in itertools.product(alphabet, repeat=6):
        st = bm.bm_prefix_states(prefix, p.FIELD)[-1]
        if choose(6, st)[0] != "long_gap":
            continue
        for suffix in itertools.product(alphabet, repeat=2):
            row = prefix + suffix
            rows.append(row + (0,)*62)
            states.append(bm.bm_prefix_states(row, p.FIELD))
    if len(rows) != json.loads((OUT / "result.json").read_text())["classical_gf4"]["long_gap"]:
        raise ValueError("exception count")
    cost = check(6, np.asarray(rows, dtype=np.uint16), states, extend=True)
    result = dict(width=900, pairs_each_way=len(rows), n=6, gates=cost,
                  value_errors=0, phase_errors=0, supported_extra_shift=2)
    print(result)
    (OUT / "stress.json").write_text(json.dumps(result, indent=2) + "\n")
