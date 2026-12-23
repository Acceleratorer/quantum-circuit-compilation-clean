"""Receipt check for the exp-165 Kaggle submission."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECEIPT = ROOT / "evals" / "2026-12-11-exp165-submit.json"


def main() -> None:
    data = json.loads(RECEIPT.read_text(encoding="utf-8"))
    assert data["submission"]["ref"] == 59701981
    assert data["submission"]["status"] == "SubmissionStatus.COMPLETE"
    assert data["submission"]["public_score"] == 33.63198
    assert data["archive"]["members"] == 18
    assert data["archive"]["testzip"] == "PASS"
    assert len(data["archive"]["sha256"]) == hashlib.sha256().digest_size * 2
    assert data["components"]["dqi"]["value_errors"] == 0
    assert data["components"]["dqi"]["phase_errors"] == 0
    print("exp-165 submission receipt: PASS")


if __name__ == "__main__":
    main()
