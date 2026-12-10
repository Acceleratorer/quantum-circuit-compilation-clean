"""Receipt check for the exp-163 public hybrid."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECEIPT = ROOT / "evals" / "2026-12-10-exp163-hybrid-chemistry.json"


def main() -> None:
    data = json.loads(RECEIPT.read_text(encoding="utf-8"))
    assert data["submission"]["ref"] == 59650937
    assert data["submission"]["public_score"] == 33.63197
    assert data["archive"]["members"] == 18
    assert data["archive"]["testzip"] == "PASS"
    assert len(data["archive"]["sha256"]) == hashlib.sha256().digest_size * 2
    assert data["components"]["dqi"]["value_errors"] == 0
    assert data["components"]["dqi"]["phase_errors"] == 0
    assert data["provenance"]["source_owned"] is False
    print("exp-163 hybrid receipt: PASS")


if __name__ == "__main__":
    main()
