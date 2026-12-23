"""Exact Boolean polynomials for all 36 independent region input wires."""

import hashlib
import json
from pathlib import Path

import kickmix as km

HERE = Path(__file__).resolve().parent


def product(a, b):
    result = set()
    for x in a:
        for y in b:
            result ^= {x | y}
    return result


def insert(basis, poly, terms):
    while poly:
        k = max(poly)
        if k not in basis:
            basis[k] = poly.copy(), terms
            return None
        row, mask = basis[k]
        poly = poly ^ row
        terms = terms ^ mask
    return sorted(terms)


def screen(rows, start):
    wires = [{1 << i} for i in range(36)]
    basis = {}
    targets = []

    def add(at, changed):
        for i in changed:
            insert(basis, wires[i], {(at, i, i)})
            for j in range(36):
                if i != j:
                    insert(basis, product(wires[i], wires[j]), {(at, i, j)})

    insert(basis, {0}, {(start, -1, -1)})
    add(start, range(36))
    for i, row in enumerate(rows, start):
        op, *args = row.split()
        a = [int(x[1:]) for x in args if x.startswith("q")]
        if op == "CCZ":
            x, y, z = a
            targets.append((i, product(product(wires[x], wires[y]), wires[z])))
        elif op == "CCX":
            x, y, z = a
            wires[z] ^= product(wires[x], wires[y])
            add(i + 1, [z])
        elif op == "CSWAP":
            x, y, z = a
            toggle = product(wires[x], wires[y] ^ wires[z])
            wires[y] ^= toggle
            wires[z] ^= toggle
            add(i + 1, [y, z])
        elif op == "SWAP":
            x, y = a
            wires[x], wires[y] = wires[y], wires[x]
        elif op == "X":
            wires[a[0]] ^= {0}
        elif op == "CX":
            wires[a[1]] ^= wires[a[0]]
        else:
            assert op in ("Z", "CZ", "NEG", "Z_POW")
    rank = len(basis)
    matches = []
    for i, v in targets:
        solution = insert(basis, v, {(i, -2, -2)})
        if solution is not None:
            matches.append(solution)
    return {
        "start": start,
        "end": start + len(rows) - 1,
        "sites": [i for i, _ in targets],
        "quadratic_rank": rank,
        "matches": matches,
    }


def main():
    base = HERE.parent / "exp-f188"
    path = base / "out/invsqrt.kmb"
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    assert digest == json.loads((base / "invsqrt.json").read_text())["circuit_sha256"]
    rows = str(km.Circuit.from_file(path, format="kmb")).splitlines()

    def boundary(s):
        return s.startswith(("HMR", "PUSH", "POP", "BIT_")) or " if " in s

    results = []
    for i, row in enumerate(rows):
        if not row.startswith("CCZ") or (results and results[-1]["end"] >= i + 1):
            continue
        a = b = i
        while a > 0 and not boundary(rows[a - 1]):
            a -= 1
        while b + 1 < len(rows) and not boundary(rows[b + 1]):
            b += 1
        results.append(screen(rows[a : b + 1], a + 1))
    assert sum(len(r["sites"]) for r in results) == 32
    data = {
        "digest": digest,
        "regions": results,
        "count": sum(len(r["matches"]) for r in results),
    }
    print(len(results), data["count"], max(r["quadratic_rank"] for r in results))
    (HERE / "results.json").write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    main()
