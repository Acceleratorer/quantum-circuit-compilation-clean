import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from align import HERE, cleanup, compiler, reorder, search


def plan(gates, out, k):
    cost, groups, maps, start, indices = search(gates, out, 206 + k)
    return (
        cost,
        groups,
        maps,
        start,
        {"parsed": reorder(gates, out, indices), "cleanup": cleanup},
        {"omitted": indices},
    )


if __name__ == "__main__":
    compiler.main(HERE, "exp-f205", plan)
