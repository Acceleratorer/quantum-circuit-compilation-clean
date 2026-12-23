"""Dependency masks are checked by direct XOR, including affine constants."""
import random
from pressure import relations


def main():
    rng = random.Random(276)
    for _ in range(50):
        columns = [rng.randrange(1 << 12) for _ in range(8)]
        columns += [columns[0] ^ columns[3], 0, columns[4] ^ columns[6]]
        rank, masks = relations(columns)
        assert len(masks) == len(columns) - rank
        for mask in masks:
            value = 0
            for j, column in enumerate(columns):
                if mask >> j & 1:
                    value ^= column
            assert value == 0
        # Independent finite-image enumeration gives rank without elimination.
        span = {0}
        for column in columns:
            span |= {v ^ column for v in span}
        assert len(span) == 1 << rank
    print('PASS:50 random packed-column dependencies and independent span enumeration')


if __name__ == '__main__':
    main()
