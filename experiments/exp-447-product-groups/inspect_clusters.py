"""Decode only the instruction windows around Exp-447 repeated-product groups."""
from pathlib import Path
import sys
import types

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments" / "exp-446-dqi-width"))
# ``columns`` is pure NumPy. Keep this narrow reader usable in minimal Python
# installs where Numba is absent; the JIT functions in width.py are not called.
try:
    import numba  # noqa: F401
except ModuleNotFoundError as error:
    if error.name != "numba":
        raise
    sys.modules["numba"] = types.SimpleNamespace(njit=lambda fn: fn)
from width import columns


def prefix_counts(op, stop):
    """Count operand-consuming opcodes before instruction ``stop``."""
    counts = np.bincount(np.asarray(op[:stop], dtype=np.uint8) & 127, minlength=128)
    return np.array([
        counts[16] + counts[17] + counts[80],
        counts[32] + counts[33] + counts[34],
        counts[48] + counts[49],
        counts[64] + counts[65] + counts[66] + counts[80],
        np.count_nonzero(op[:stop] >= 128),
    ], dtype=np.int64)


def decode_window(tables, start, stop):
    op, a3, b3, c3, a2, b2, a1, bit, cond = tables
    base1, base2, base3, basebit, basecond = prefix_counts(op, start)
    codes = np.asarray(op[start:stop])
    g = codes & 127
    family = np.select(
        [np.isin(g, [16, 17, 80]), np.isin(g, [32, 33, 34]),
         np.isin(g, [48, 49]), np.isin(g, [64, 65, 66, 80]), codes >= 128],
        [1, 2, 3, 4, 5], default=0,
    )
    before = np.zeros((5, len(codes)), dtype=np.int64)
    categories = [np.isin(g, [16, 17, 80]), np.isin(g, [32, 33, 34]),
                  np.isin(g, [48, 49]), np.isin(g, [64, 65, 66, 80]), codes >= 128]
    for k, category in enumerate(categories):
        before[k] = np.cumsum(category) - category
    rows = []
    depth = 0
    for j, code in enumerate(codes):
        code = int(code)
        gate = code & 127
        operands = ""
        if family[j] == 1:
            x = int(a1[base1 + before[0, j]])
            operands = f"q[{x}]"
            if gate == 80:
                t = int(bit[basebit + before[3, j]])
                operands += f", bit[{t}]"
        elif family[j] == 2:
            k = base2 + before[1, j]
            operands = f"q[{int(a2[k])}], q[{int(b2[k])}]"
        elif family[j] == 3:
            k = base3 + before[2, j]
            operands = f"q[{int(a3[k])}], q[{int(b3[k])}], q[{int(c3[k])}]"
        elif family[j] == 4:
            t = int(bit[basebit + before[3, j]])
            operands = f"bit[{t}]"
        if code >= 128:
            b = int(cond[basecond + before[4, j]])
            operands += (", " if operands else "") + f"cond[{b}]"
        rows.append((start + j, depth, code, operands))
        if code == 129:
            depth += 1
        elif code == 1:
            depth -= 1
    return rows


def operations(rows):
    return [(code, operands) for _, _, code, operands in rows if code]


def describe(rows):
    events = operations(rows)
    return {
        "instructions": len(rows),
        "gates": len(events),
        "opcode_counts": {code: sum(op == code for op, _ in events)
                          for code in sorted({op for op, _ in events})},
        "palindrome": events == events[::-1],
        "events": events,
    }


def main(kmb):
    data_dir = Path(__file__).resolve().parent
    tables = list(columns(Path(kmb)))
    saved = np.load(data_dir / "locations.npz")
    loc, clusters = saved["loc"], saved["clusters"]
    for left, right, count in clusters:
        left, right, count = int(left), int(right), int(count)
        start = int(loc[left, 0])
        stop = int(loc[right + count - 1, 0]) + 1
        print(f"\n## product groups {left}..{left+count-1} / {right}..{right+count-1}; instructions {start}..{stop-1}")
        rows = decode_window(tables, start, stop)
        whole = describe(rows)
        a_start = int(loc[left, 0])
        a_stop = int(loc[left + count - 1, 0]) + 1
        b_start = int(loc[right, 0])
        b_stop = int(loc[right + count - 1, 0]) + 1
        a = describe(decode_window(tables, a_start, a_stop))["events"]
        b = describe(decode_window(tables, b_start, b_stop))["events"]
        print(f"gate counts={whole['opcode_counts']}; total={whole['gates']}; full-window palindrome={whole['palindrome']}")
        print(f"paired blocks: A={len(a)} gates, B={len(b)} gates, exact_same={a == b}, exact_reverse={a == b[::-1]}")
        print("A first/last CCX operands:")
        ccx = [(code, operands) for code, operands in a if (code & 127) in (48, 49)]
        print(f"  first={ccx[:3]}")
        print(f"  last={ccx[-3:]}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python inspect_clusters.py PATH_TO_dqi.kmb")
    main(sys.argv[1])
