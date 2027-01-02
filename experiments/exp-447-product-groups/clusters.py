"""Group aligned shared-factor contacts into consecutive 42-product spans."""
from pathlib import Path
import sys

import numpy as np

from groups import directions, factors
from transport import offsets
from width import columns, scan

OUT = Path(__file__).resolve().parent


def main(member):
    tables = list(columns(Path(member)))
    spare = scan(*tables)[-1]
    data = factors(*tables, 447)
    observed = directions(*tables[:7], 447, False)
    locations = offsets(tables[0], len(data))

    contact = {}
    pairs = []
    for index in np.flatnonzero(data[:, 2]):
        first, second, guard, _ = map(int, data[index])
        for factor in (first, second, first ^ second):
            key = (guard, int(observed[index]), factor)
            if observed[index] and key in contact:
                pairs.append((contact[key], int(index)))
            contact[key] = int(index)

    clusters = []
    for first, second in pairs:
        if (clusters and first == clusters[-1][0] + clusters[-1][2]
                and second == clusters[-1][1] + clusters[-1][2]):
            clusters[-1][2] += 1
        else:
            clusters.append([first, second, 1])

    for first, second, count in clusters:
        start = int(locations[first, 0])
        stop = int(locations[second + count - 1, 0])
        low = int(spare[first:second + count].min())
        high = int(spare[first:second + count].max())
        print(first, second, count, start, stop, low, high, flush=True)

    np.savez(OUT / "locations.npz", loc=locations, spare=spare, clusters=clusters)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python clusters.py PATH_TO_dqi.kmb")
    main(sys.argv[1])
