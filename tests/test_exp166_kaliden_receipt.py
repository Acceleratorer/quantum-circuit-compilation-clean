"""Receipt check for the exp-166 Kaliden chemistry hybrid."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECEIPT = ROOT / "evals" / "2026-12-11-exp166-kaliden-chem.json"


def main() -> None:
    data = json.loads(RECEIPT.read_text(encoding="utf-8"))
    assert data["submission"]["ref"] == 59708689
    assert data["submission"]["status"] == "SubmissionStatus.COMPLETE"
    assert data["submission"]["public_score"] == 33.63199
    assert data["archive"]["members"] == 18
    assert data["archive"]["testzip"] == "PASS"
    assert len(data["archive"]["sha256"]) == hashlib.sha256().digest_size * 2
    assert data["components"]["chemistry"]["status"] == "PASS"
    assert data["components"]["dqi"]["value_errors"] == 0
    assert data["components"]["dqi"]["phase_errors"] == 0
    assert data["local_geometric_mean"] > data["previous_local_geometric_mean"]
    print("exp-166 Kaliden receipt: PASS")


if __name__ == "__main__":
    main()
