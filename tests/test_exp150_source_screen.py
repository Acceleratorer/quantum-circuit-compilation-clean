import json
from pathlib import Path

def test_exp150_negative_screen_is_explicit():
    p = Path(__file__).parents[1] / "evals" / "2026-12-03-exp150-source-screen.json"
    data = json.loads(p.read_text(encoding="utf-8"))
    assert data["complete_source_owned_lead"] is False
    assert data["build_started"] is False
    assert data["submission_made"] is False
