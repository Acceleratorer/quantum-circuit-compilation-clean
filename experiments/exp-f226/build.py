"""Encode the initial output products before streaming high-wire updates."""
from importlib import import_module
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
stream = import_module("experiments.exp-f207.build")


def compile_prefix(lines, rows, gates, out, windows, snaps, mask):
    c = stream.c
    start = min(snaps)
    # At the initial snapshot all high wires are live. Solve the low
    # coefficients on those same wires jointly with the following outputs.
    prefix = [
        ("out", windows[j][start], j, [c.expr(stream.TABLE, v) for v in (x, y)])
        for j, x, y in c.blocks(rows)[0]
    ]
    stream.middle(lines, rows, gates, out, windows, snaps, mask, prefix=prefix)


if __name__ == "__main__":
    stream.main(HERE, compile_prefix, encode_first=True)
