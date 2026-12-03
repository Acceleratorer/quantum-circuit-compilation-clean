import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_exp143_apache_dataset_is_closed_by_dqi_gate():
    receipt = json.loads(
        (ROOT / "evals/2026-12-03-exp143-apache-dataset-audit.json").read_text(
            encoding="utf-8"
        )
    )
    assert receipt["status"] == "closed_no_go_score_gate"
    assert receipt["dataset"]["manifest_rows"] == 824
    assert receipt["dataset"]["catalog_files"] == 10469
    dqi = receipt["best_manifest_picks"]["dqi"]
    assert dqi["zero_failure_cost"] > receipt["screen"]["derived_source_owned_dqi_tie_gate"]
    assert receipt["screen"]["projected_portfolio_gm_is_kaggle_score"] is False
    assert receipt["provenance"]["payload_downloaded"] is False
    assert "Do not build or submit" in receipt["decision"]
