"""Factor a common-control linear run into rank-one updates."""


def indices(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def columns(ops, width):
    rows = [1 << i for i in range(width)]
    for gate, i, j in ops:
        if gate in ("CSWAP", "SWAP"):
            rows[i], rows[j] = rows[j], rows[i]
        else:
            rows[j] ^= rows[i]
    cols = [0] * width
    for i, row in enumerate(rows):
        for j in indices(row):
            cols[j] |= 1 << i
    return cols


def factor(ops):
    n = 1 + max(max(i, j) for _, i, j in ops)
    original = columns(ops, n)
    matrix = original.copy()
    result = []
    for i in range(n):
        v = matrix[i] ^ (1 << i)
        if not v:
            continue
        # Left-multiply by I + v f, fixing column i and all earlier
        # columns. If A_ii=0, invertibility gives another set bit j>i.
        f = 1 << i
        before = []
        if v & f:
            j = next(indices(v & ~((2 << i) - 1)))
            f |= 1 << j
            before.append(("CX", j, i))
        for k, col in enumerate(matrix):
            if (col & f).bit_count() % 2:
                matrix[k] ^= v
        # In the conjugated basis the source is i and v_i is zero.
        pivot, *others = indices(v & ~(1 << i))
        before.extend(("CX", pivot, k) for k in others)
        result.extend(before + [("CCX", i, pivot)] + before[::-1])
    result.reverse()
    if columns(result, n) != original or columns([g for g in result if g[0] == "CX"], n) != [1 << k for k in range(n)]:
        raise ValueError("linear block mismatch")
    return result


def optimize(kmx):
    lines = kmx.splitlines()
    out = []
    i = blocks = saved = 0
    while i < len(lines):
        parts = lines[i].split()
        if len(parts) != 4 or parts[0] not in ("CCX", "CSWAP") or not all(x.startswith("q") for x in parts[1:]):
            out.append(lines[i])
            i += 1
            continue
        control = parts[1]
        ops = []
        start = i
        while i < len(lines):
            fields = lines[i].split()
            if len(fields) != 4 or fields[0] not in ("CCX", "CSWAP") or fields[1] != control:
                break
            if not all(x.startswith("q") for x in fields[2:]):
                break
            ops.append((fields[0], int(fields[2][1:]), int(fields[3][1:])))
            i += 1
        if len(ops) > 1:
            reduced = factor(ops)
            delta = len(ops) - sum(g == "CCX" for g, _, _ in reduced)
            if delta > 0:
                saved += delta
                blocks += 1
                for gate, x, y in reduced:
                    prefix = "CCX " + control if gate == "CCX" else "CX"
                    out.append(f"{prefix} q{x} q{y}")
                continue
        out.extend(lines[start:i])
    return "\n".join(out), blocks, saved
