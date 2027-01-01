"""Screen moving cubic phases to quadratic phases across nearby wire updates."""
from pathlib import Path
import sys
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parent / "exp-444-invsqrt-span"))
from screen import km, SOURCE, PIN, hashlib, np, itertools, random, json


def trace(lines, seed):
    n = 131072
    rng = random.Random(seed)
    xs = np.concatenate([np.arange(1, n//2+1), np.random.default_rng(seed).integers(1, 3133452, n//2)])
    ones = (1 << n)-1
    q = [int.from_bytes(np.packbits((xs >> j) & 1, bitorder="little"), "little")
         for j in range(22)] + [0]*14
    initial = q.copy()
    bits = [0]*2000
    stack = [ones]
    targets = {}
    changes = []
    snapshots = {}
    for i, line in enumerate(lines):
        if i % 64 == 0:
            snapshots[i] = tuple(q)
        op, *w = line.split()
        if op == "POP_CONDITION":
            stack.pop()
            continue
        mask = stack[-1]
        if "if" in w:
            mask &= bits[int(w[-1][1:])]
            w = w[:-2]
        if op == "PUSH_CONDITION":
            stack.append(mask)
            continue
        if op in {"APPEND_TO_REGISTER", "REGISTER", "Z_POW", "NEG", "Z", "CZ"}:
            continue
        ids = [int(v[1:]) for v in w]
        if op == "BIT_INVERT":
            bits[ids[0]] ^= mask
            continue
        if op == "HMR":
            x, y = ids
            bits[y] ^= (bits[y] ^ rng.getrandbits(n)) & mask
            q[x] &= ~mask
            changes.append((i, x, q[x]))
            continue
        t = ids[-1]
        if op == "CCZ":
            if mask:
                targets[i] = (mask, mask & q[ids[0]] & q[ids[1]] & q[t])
            continue
        if op == "CCX":
            q[t] ^= mask & q[ids[0]] & q[ids[1]]
        elif op == "CX":
            q[t] ^= mask & q[ids[0]]
        elif op == "X":
            q[t] ^= mask
        elif op in ("SWAP", "CSWAP"):
            if op == "CSWAP":
                mask &= q[ids[0]]
            x = ids[-2]
            delta = mask & (q[x] ^ q[t])
            q[x] ^= delta
            q[t] ^= delta
            changes.append((i, x, q[x]))
        else:
            raise ValueError(line)
        changes.append((i, t, q[t]))
    if q != initial or stack != [ones]:
        raise ValueError("trace mismatch")
    return targets, changes, snapshots


def guard_times(lines):
    latest, stack, times = {}, [0], {}
    for i, line in enumerate(lines):
        op, *w = line.split()
        now = stack[-1]
        if "if" in w:
            now = max(now, latest.get(w[-1], 0))
        if op == "PUSH_CONDITION":
            stack.append(now)
        elif op == "POP_CONDITION":
            stack.pop()
        elif op in ("HMR", "BIT_INVERT"):
            latest[w[1] if op == "HMR" else w[0]] = i+1
        elif op == "CCZ":
            times[i] = now
    return times


def solve(site, target, changes, snapshots, start, lines):
    mask, value = target
    def unpack(v):
        return np.unpackbits(np.frombuffer(v.to_bytes(16384, "little"), dtype=np.uint8),
                             bitorder="little")
    # Use the same active rows for both timing models.
    rows = np.flatnonzero(unpack(mask))
    if site not in (33513, 33524):
        rows = rows[np.random.default_rng(site).permutation(len(rows))[:8192]]
    def pack(v):
        return int.from_bytes(np.packbits(unpack(v)[rows], bitorder="little"), "little")
    goal = pack(value)
    base = start//64*64
    live = list(snapshots[base])
    for pos, x, v in changes:
        if base <= pos < start:
            live[x] = v
    q = list(map(pack, live))
    basis, terms = {}, []
    def add(v, info):
        idx = len(terms)
        a = 1 << idx
        while v:
            key = v.bit_length()
            if key not in basis:
                basis[key] = (v, a)
                terms.append(info)
                return
            y, z = basis[key]
            v ^= y
            a ^= z
    add((1 << len(rows))-1, [start])
    for i in range(36):
        add(q[i], [start, i])
        for j in range(i):
            add(q[i] & q[j], [start, i, j])
    for pos, x, v in changes:
        if pos < start or pos > site+192:
            continue
        q[x] = pack(v)
        op, *w = lines[pos].split()
        touched = [x]
        if op in ("SWAP", "CSWAP"):
            touched = [int(z[1:]) for z in w if z.startswith("q")][-2:]
            if x != touched[-1]:
                continue
        for a in touched:
            add(q[a], [pos+1, a])
            for j in range(36):
                if j != a:
                    add(q[a] & q[j], [pos+1, a, j])
    a = 0
    while goal and goal.bit_length() in basis:
        y, z = basis[goal.bit_length()]
        goal ^= y
        a ^= z
    fit = None if goal else [term for i, term in enumerate(terms) if a >> i & 1]
    return dict(site=site, samples=len(rows), rank=len(basis), fit=fit)


if __name__ == "__main__":
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == PIN
    lines = str(km.Circuit.from_file(SOURCE, format="kmb")).splitlines()
    targets, changes, snapshots = trace(lines, 445)
    times = guard_times(lines)
    report = []
    for i, target in targets.items():
        early = max(0, i-256)
        start = max(early, times[i])
        r = solve(i, target, changes, snapshots, start, lines)
        relaxed = solve(i, target, changes, snapshots, early, lines) if start > early else r
        r.update(start=start, end=min(i+193, len(lines)), relaxed_fit=relaxed["fit"] is not None)
        print(i, start, r["samples"], r["rank"], r["relaxed_fit"], r["fit"] is not None, flush=True)
        report.append(r)
    (OUT / "causal.json").write_text(json.dumps(report, indent=2) + "\n")
