import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from module.exp_122_h195_rank import screen


def test_source_initial_map_full_rank_and_uv_independent():
    result = screen()
    assert result["matrix_rows"] == 70
    assert result["matrix_columns"] == 70
    assert result["full_rank"] == 70
    assert result["rank_without_last_output_word"] == 69
    assert result["rank_without_last_two_output_words"] == 68
    assert result["direct_linear_word_elimination_refuted"] is True
