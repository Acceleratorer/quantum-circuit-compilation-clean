"""Read Kaggle's leaderboard ZIP in memory and write a compact score receipt."""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import zipfile


def pick(row, *names):
    folded = {key.casefold().replace(" ", ""): value for key, value in row.items()}
    for name in names:
        key = name.casefold().replace(" ", "")
        if key in folded:
            return folded[key]
    return ""


def build_receipt(archive, team_id, previous_best):
    archive = Path(archive)
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    with zipfile.ZipFile(archive) as bundle:
        members = [name for name in bundle.namelist() if name.casefold().endswith(".csv")]
        if len(members) != 1:
            raise ValueError(f"expected one leaderboard CSV, found {members}")
        with bundle.open(members[0]) as stream:
            rows = list(csv.DictReader(io.TextIOWrapper(stream, encoding="utf-8-sig")))

    ranked = []
    for row in rows:
        score_text = pick(row, "Score")
        if not score_text:
            continue
        ranked.append({
            "id": int(pick(row, "TeamId", "Team ID", "teamId")),
            "name": pick(row, "TeamName", "Team Name", "teamName"),
            "score": float(score_text),
            "submission_date": pick(row, "SubmissionDate", "Submission Date", "submissionDate"),
            "rank": int(pick(row, "Rank", "rank") or len(ranked) + 1),
        })
    if not ranked:
        raise ValueError("leaderboard contains no ranked teams")
    team = next((row for row in ranked if row["id"] == team_id), None)
    if team is None:
        raise ValueError(f"team {team_id} not present in public leaderboard")
    leader = max(ranked, key=lambda row: row["score"])
    return {
        "captured_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "source": "Kaggle CLI competitions leaderboard --download",
        "archive_sha256": digest,
        "archive_member": members[0],
        "rows": len(rows),
        "ranked_teams": len(ranked),
        "team": {key: team[key] for key in ("id", "name", "rank", "score", "submission_date")},
        "leader": {key: leader[key] for key in ("id", "name", "rank", "score", "submission_date")},
        "gap": round(leader["score"] - team["score"], 5),
        "teams_above_previous_best": sum(row["score"] > previous_best for row in ranked),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("archive")
    parser.add_argument("output")
    parser.add_argument("--team-id", type=int, required=True)
    parser.add_argument("--previous-best", type=float, required=True)
    args = parser.parse_args()
    receipt = build_receipt(args.archive, args.team_id, args.previous_best)
    Path(args.output).write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
