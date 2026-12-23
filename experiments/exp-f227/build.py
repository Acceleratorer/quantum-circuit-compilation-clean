"""Share low products with the output word and erase encoded scratch directly."""
from importlib import import_module
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
stream = import_module("experiments.exp-f207.build")
c = stream.c


def finish(lines, rows, snaps, q):
    tail = rows[max(snaps) + 1:]
    for i in range(3, 11):
        expected = stream.expand(sum((x >> (i - 3) & 1) << x for x in range(153)))
        assert q[i] == expected, i
    for row in tail:
        if row.startswith("HMR"):
            i = int(row.split()[1][1:])
            target = q.pop(i)
            lines.append(f"HMR q{i} b0")
            stream.phase_repair(lines, q, target)
    assert set(q) == set(range(11))


def compile_all(lines, rows, gates, out, windows, snaps, mask, *, keep=10, planner=stream.partition):
    groups = c.blocks(rows)

    def group(items, at):
        return [("out", windows[j][at], j, [c.expr(stream.TABLE, v) for v in (x, y)])
                for j, x, y in items]

    suffix = group(groups[-1], max(snaps))
    # The high address bits must emerge without any added low monomials.
    for row in rows[max(snaps) + 1:]:
        if row.startswith("HMR"):
            break
        if row.startswith("CX "):
            ids = [int(x[1:]) for x in row.split()[1:]]
            if all(i in c.HIGH for i in ids):
                suffix.append(("cx", ids))
    order = [int(row.split()[1][1:]) for row in rows[max(snaps) + 1:]
             if row.startswith("HMR") and not row.startswith("HMR q46 ")]
    # Leave the last measured wires unencoded for quadratic phase repair.
    suffix.append(("clean", list(range(3, 11)) + order[-keep:]))
    outputs = {}
    for j, value in enumerate(out):
        for i in c.bits(c.expr(stream.TABLE, c.low(value))):
            if i < 128:
                lines.append(f"CX q{i} q{11 + j}")
            else:
                outputs.setdefault(i - 128, []).append(11 + j)
    return stream.middle(lines, rows, gates, out, windows, snaps, mask,
                         prefix=group(groups[0], min(snaps)), suffix=suffix,
                         outputs=outputs, finish=finish, planner=planner)


if __name__ == "__main__":
    stream.main(HERE, compile_all, encode_first=True)
