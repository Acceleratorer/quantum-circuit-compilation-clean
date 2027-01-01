"""Check repeated V7 products for exact linear transport across intervening gates."""
from repeat import run
from width import columns, PIN, OUT, json, sys, Path, njit, np


@njit
def offsets(op, n):
    loc = np.zeros((n, 4), dtype=np.int64)
    depth = i1 = i2 = i3 = 0
    for i in range(len(op)):
        code = int(op[i])
        kind = (code & 127) >> 4
        if code == 129:
            depth += 1
        if code == 1:
            depth -= 1
        if kind == 1 or kind == 5:
            i1 += 1
        if kind == 2:
            i2 += 1
        if kind == 3:
            loc[i3, 0], loc[i3, 1], loc[i3, 2], loc[i3, 3] = i, i1, i2, depth
            i3 += 1
    return loc


@njit
def move(loc, start, end, op, a3, b3, c3, a2, b2, a1, reverse, relax=False):
    # Test XOR transport even granting identical products at the endpoints.
    # Passes are only leads, since the contact hash is not a proof.
    d = np.zeros(900, dtype=np.uint8)
    if loc[start, 3] or loc[end, 3]:
        return 1
    src = end if reverse else start
    dst = start if reverse else end
    d[c3[src]] = 1
    i, i1, i2, depth = loc[src]
    step = -1 if reverse else 1
    i3 = src if reverse else src+1
    for j in range(i+step, loc[dst, 0], step):
        code = op[j]
        if code == 129 or code == 1:
            depth += step if code == 129 else -step
            continue
        g = code & 127
        conditional = depth != 0 or code >= 128
        if 32 <= g <= 34:
            if reverse:
                i2 -= 1
            a, b = a2[i2], b2[i2]
            if not reverse:
                i2 += 1
            if g == 32:
                if not relax and (d[a] or d[b]):
                    return 5
            elif g == 33:
                if conditional and d[a]:
                    return 3
                d[b] ^= d[a]
            else:
                if conditional and d[a] != d[b]:
                    return 3
                d[b], d[a] = d[a], d[b]
        elif g == 49 or g == 48:
            if reverse:
                i3 -= 1
            if (g == 49 or not relax) and (d[a3[i3]] or d[b3[i3]] or (g == 48 and d[c3[i3]])):
                return 2
            if not reverse:
                i3 += 1
        elif g == 80 or g == 16 or g == 17:
            if reverse:
                i1 -= 1
            a = a1[i1]
            if not reverse:
                i1 += 1
            if d[a] and g == 80:
                if not relax or reverse or conditional:
                    return 4
                d[a] = 0
            if not relax and d[a] and g == 16:
                return 5
        elif g not in (0,64,65,66):
            raise ValueError("opcode")
    if d[a3[dst]] or d[b3[dst]]:
        return 6
    return 0


if __name__ == "__main__":
    tables = list(columns(Path(sys.argv[1])))
    hits, counts, live = run(*tables, 446)
    alt, counts2, live2 = run(*tables, 7446)
    if not np.array_equal(hits, alt) or live != live2 or not np.array_equal(counts, counts2):
        raise ValueError("unstable fingerprints")
    loc = offsets(tables[0], len(tables[1]))
    spare = np.load(OUT / "spare.npy")
    pairs = hits[hits[:,2]==4]
    report = dict(parent=PIN, live=live, inactive=int(counts[1]),
                  simplified=int(counts[2]+counts[3]), repeated=len(pairs),
                  positive_slack=0, forward=[0]*7, backward=[0]*7, phase_free_forward=[0]*7, phase_free_backward=[0]*7, examples=[])
    for _, end, _, start, _ in pairs:
        if spare[start:end+1].min() > 0:
            report["positive_slack"] += 1
        for reverse, key in enumerate(("forward","backward")):
            reason = move(loc, start, end, *tables[:7], bool(reverse))
            report[key][reason] += 1
            relaxed = move(loc, start, end, *tables[:7], bool(reverse), True)
            report["phase_free_"+key][relaxed] += 1
            if not relaxed and len(report["examples"]) < 10:
                report["examples"].append([key, int(start), int(end)])
    print(report, flush=True)
    (OUT / "audit.json").write_text(json.dumps(report, indent=2) + "\n")
