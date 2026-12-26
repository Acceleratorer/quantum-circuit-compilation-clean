"""Start states of the 15 chemistry loaders on every address, for reuse.py --inputs.

Loader k starts from selection = a and the words of batch k-1 (zero for k = 0). The words come from running the
loaders in order on the all-zero-outcome trace, which loads the same words as any other trace.

    python loader_inputs.py DIR_WITH_dfthcsos_angle_k_N.kmx [--addresses 1219]
"""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from reuse import parse, run, slices  # noqa: E402

SEL, WORD, J = 11, 7, 5


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir")
    ap.add_argument("--addresses", type=int, default=1219)
    a = ap.parse_args()
    n = a.addresses
    ones = (1 << n) - 1
    state = np.arange(n, dtype=np.uint64)
    for k in range(15):
        path = Path(a.dir) / f"dfthcsos_angle_k_{k}.kmx"
        np.save(Path(a.dir) / f"loader_inputs_{k}.npy", state)
        rows = parse(path)
        width = 1 + max(int(t[1:]) for _, _, args, _ in rows for t in args if t[0] == "q" and t[1:].isdigit())
        q = slices(state, width)
        run(rows, q, ones, lambda line: 0)
        bits = [np.unpackbits(np.frombuffer(v.to_bytes((n + 7) // 8, "little"), np.uint8), bitorder="little")[:n]
                for v in q]
        out = sum(bits[w].astype(np.uint64) << np.uint64(w) for w in range(SEL + J * WORD))
        assert all(not bits[w].any() for w in range(SEL + J * WORD, width)), f"loader {k} leaves scratch set"
        assert np.array_equal(out & np.uint64((1 << SEL) - 1), np.arange(n, dtype=np.uint64)), "selection changed"
        print(f"loader {k}: {width} wires, words loaded on {int((out >> np.uint64(SEL) != 0).sum())} of {n} addresses")
        state = out


if __name__ == "__main__":
    main()
