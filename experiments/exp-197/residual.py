from inspect_cache import base, m, parse, signs


def substitute(expr):
    for i, wire in enumerate(signs):
        assert (expr >> wire & 1) == (expr >> (wire-1) & 1)
        if expr >> wire & 1:
            expr ^= 1 << (wire-1)
    return expr


def evaluate(gates, out, keep):
    xs = [sum(((x >> j) & 1) << x for x in range(m.N)) for j in range(11)]
    state = xs + [0]*35 + [m.MASK]
    for j, mask in zip(signs, [3,5,6,9,10]):
        state[j] = sum(1 << x for x in range(m.N) if (x & mask) == mask)

    def val(mask):
        value = 0
        for j in base.set_bits(substitute(mask)):
            value ^= state[j]
        return value

    for i, (_,a,b,t) in enumerate(gates):
        state.append(val(a) & val(b) if i < keep or i >= 82 else 0)
    return [val(v) for v in out], state


def compress(val, lo):
    return sum(((val >> x) & 1) << (x//16) for x in range(lo, m.N, 16))


def rank(rows):
    return len(base.factor(rows))


if __name__ == '__main__':
    family = m.load()
    for i, pair in enumerate(m.paired_states(family)):
        g, out = parse(family[i])
        if len(g) >= 220:
            continue
        full, state = evaluate(g, out, 82)
        assert full == [(v ^ (v >> m.N)) & m.MASK for v in pair[11:46]]
        approx, _ = evaluate(g, out, 77)
        for lo in range(16):
            delta = [compress(x^y, lo) for x,y in zip(full,approx)]
            if not any(delta):
                continue
            available = [compress(v,lo) for v in state[:47+50]]
            print(i,lo,rank(delta),rank(available),rank(available+delta)-rank(available))
