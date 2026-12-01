"""Exact GF(2^12) rank screen for the source-owned 70-word initial map.

The QV2 source maps 70 syndrome words to 70 payload words before synthesis.
This screen asks whether the last two payload words can be recovered as a
linear function of the other 68 words. They cannot if the map is full rank.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DQI = ROOT / "src" / "dqi" / "pro_q2_897"
sys.path.insert(0, str(DQI / "exp" / "confluent_extract"))
sys.path.insert(0, str(DQI / "playbook" / "exp" / "cf_check"))
from model import constants  # type: ignore  # noqa: E402
from audit import Field  # type: ignore  # noqa: E402

FIELD = Field(12, 0x1053)


def gf_rank(matrix: list[list[int]]) -> int:
    """Return row rank over GF(2^12)."""
    if not matrix:
        return 0
    a = [row[:] for row in matrix]
    rows, cols = len(a), len(a[0])
    rank = 0
    for col in range(cols):
        pivot = next((i for i in range(rank, rows) if a[i][col]), None)
        if pivot is None:
            continue
        a[rank], a[pivot] = a[pivot], a[rank]
        inv = FIELD.inv(a[rank][col])
        a[rank] = [FIELD.mul(x, inv) if x else 0 for x in a[rank]]
        for i in range(rank + 1, rows):
            if a[i][col]:
                factor = a[i][col]
                a[i] = [x ^ FIELD.mul(factor, y) for x, y in zip(a[i], a[rank])]
        rank += 1
    return rank


def screen() -> dict[str, int | bool | str]:
    matrix = [list(row) for row in constants(35)[3]]
    full = gf_rank(matrix)
    without_v = gf_rank(matrix[:-1])
    without_uv = gf_rank(matrix[:-2])
    result = {
        "experiment": "exp-122",
        "map": "source_owned_qv2_initial_70_word_map",
        "field": "GF(2^12)",
        "matrix_rows": len(matrix),
        "matrix_columns": len(matrix[0]),
        "full_rank": full,
        "rank_without_last_output_word": without_v,
        "rank_without_last_two_output_words": without_uv,
        "last_word_adds_rank": full - without_v,
        "last_two_words_add_rank": full - without_uv,
        "direct_linear_word_elimination_refuted": full == 70 and without_uv == 68,
        "source_owned": True,
        "decision": "CLOSE_DIRECT_LINEAR_UV_ELIMINATION",
    }
    return result


if __name__ == "__main__":
    import json
    print(json.dumps(screen(), indent=2))
