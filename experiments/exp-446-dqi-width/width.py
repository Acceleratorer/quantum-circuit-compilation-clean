"""Track guaranteed affine relations along the pinned V7 DQI instruction stream."""
import hashlib
import json
from pathlib import Path
import struct
import sys

import numpy as np
from numba import njit

OUT = Path(__file__).resolve().parent
PIN = "85ce563cc62f6f1e8bbd4c7ba00cc20e3db6c24d9e01ea10603e8f04ffd54bf0"


def columns(path):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != PIN:
            raise ValueError("unexpected V7 member")
    with path.open("rb") as f:
        f.seek(104)
        sections = {}
        inputs = []
        while h := f.read(16):
            tag, size = struct.unpack("<QQ", h)
            if tag:
                sections[tag] = (f.tell(), size)
                f.seek(size, 1)
            else:
                data = f.read(size)
                length, count = struct.unpack_from("<II", data)
                inputs.extend(x & 0x7fffffff for x in struct.unpack_from(
                    f"<{count}I", data, length+8) if x >> 31)
        if sorted(inputs) != list(range(840)):
            raise ValueError("unexpected register bank")
    for tag in range(1, 10):
        offset, size = sections[tag]
        step = 1 if tag == 1 else 4
        yield np.memmap(path, mode="r", dtype="u1" if tag == 1 else "<u4",
                        offset=offset, shape=(size//step,))


@njit
def forget(rel, wire, rank):
    # Columns store participation in the independent affine equations.
    # Pivot one equation away, removing the wire from all remaining rows.
    for k in range((rank+63)//64):
        word = rel[wire, k]
        if not word:
            continue
        pivot = word & (np.uint64(0)-word)
        last = np.uint64(1) << np.uint64((rank-1) % 64)
        tail = (rank-1)//64
        mask = rel[wire].copy()
        for x in range(900):
            if rel[x, k] & pivot:
                for j in range(tail+1):
                    rel[x, j] ^= mask[j]
            if rel[x, tail] & last:
                rel[x, k] |= pivot
                rel[x, tail] ^= last
        return rank-1
    return rank


@njit
def scan(op, a3, b3, c3, a2, b2, a1, bit, cond):
    rel = np.zeros((900, 15), dtype=np.uint64)
    for i in range(60):
        rel[840+i, 0] = np.uint64(1) << np.uint64(i)
    rank = 60
    depth = i1 = i2 = i3 = ib = ic = 0
    costs = np.zeros(901, dtype=np.int64)
    widths = np.zeros(901, dtype=np.int64)
    peaks = np.zeros(901, dtype=np.int64)
    spare = np.empty(len(a3), dtype=np.int16)
    first = -1
    longest = streak = runs = 0
    for i in range(len(op)):
        code = int(op[i])
        conditional = depth > 0 or code >= 128
        if code >= 128:
            ic += 1
        g = code & 127
        if g == 1:
            depth += 1 if code == 129 else -1
        elif g == 17 or g == 16 or g == 80:
            x = a1[i1]
            i1 += 1
            if g == 80:
                ib += 1
                rank = forget(rel, x, rank)
                if not conditional:
                    rel[x, rank//64] |= np.uint64(1) << np.uint64(rank%64)
                    rank += 1
            elif g == 17 and conditional:
                rank = forget(rel, x, rank)
        elif 32 <= g <= 34:
            x, y = a2[i2], b2[i2]
            i2 += 1
            if g == 33:
                if conditional:
                    rank = forget(rel, y, rank)
                else:
                    for j in range((rank+63)//64):
                        rel[x, j] ^= rel[y, j]
            if g == 34:
                if conditional:
                    rank = forget(rel, x, rank)
                    rank = forget(rel, y, rank)
                else:
                    for j in range((rank+63)//64):
                        rel[x, j], rel[y, j] = rel[y, j], rel[x, j]
        elif g == 48 or g == 49:
            if g == 49:
                rank = forget(rel, c3[i3], rank)
            spare[i3] = rank
            costs[900-rank] += 1
            i3 += 1
        elif 64 <= g <= 66:
            ib += 1
        elif g != 0:
            raise ValueError("opcode")
        widths[900-rank] += 1
        if rank == 0:
            if first < 0:
                first = i
            if not streak:
                runs += 1
            streak += 1
            longest = max(streak, longest)
            peaks[g] += 1
        else:
            streak = 0
    if depth or i1 != len(a1) or i2 != len(a2) or i3 != len(a3) or ib != len(bit) or ic != len(cond):
        raise ValueError("section mismatch")
    return costs, widths, peaks, first, runs, longest, rank, spare


if __name__ == "__main__":
    tables = list(columns(Path(sys.argv[1])))
    costs, widths, peaks, first, runs, longest, rank, spare = scan(*tables)
    np.save(OUT / "spare.npy", spare)
    def nonzero(a):
        return {str(i): int(v) for i, v in enumerate(a) if v}
    report = dict(parent=PIN, first_full=first, runs=runs, longest=longest,
                  final_relations=rank, static_by_width=nonzero(costs),
                  instructions_by_width=nonzero(widths), at_full_by_opcode=nonzero(peaks))
    print(first, runs, longest, rank, costs[900], widths[900], sum(costs))
    (OUT / "width.json").write_text(json.dumps(report, indent=2) + "\n")
