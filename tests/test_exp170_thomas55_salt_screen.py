"""Regression gate for the exp-170 multi-salt screen."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "evals" / "2026-12-12-exp170-thomas55-salt-screen.json"


def main() -> None:
    data = json.loads(DATA.read_text(encoding="utf-8"))
    assert data["candidate"].endswith("dqi_scope_safe.kmb")
    assert data["shots"] == 102400
    assert data["screen"] == "REJECT_FAILURES"
    assert data["failure_runs"] == 1
    by_salt = {row["salt"]: row for row in data["results"]}
    assert by_salt["sweep-0"]["value_errors"] == 1
    for salt in ("", "sweep-1", "sweep-2"):
        assert by_salt[salt]["value_errors"] == 0
        assert by_salt[salt]["phase_errors"] == 0
    print("exp-170 salt screen: PASS")


if __name__ == "__main__":
    main()
