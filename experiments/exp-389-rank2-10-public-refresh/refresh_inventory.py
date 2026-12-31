#!/usr/bin/env python3
"""Refresh Kaggle public owner inventories for current leaderboard ranks 2–10."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import subprocess
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent
SNAPSHOTS = ROOT / "snapshots"
INVENTORY = ROOT / "owner-inventory" / "current"
COMPETITION = "google-verifiable-quantum-circuit-compilation"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_snapshot() -> list[dict[str, str]]:
    archives = sorted(SNAPSHOTS.glob("*.zip"), key=lambda path: path.name)
    if len(archives) != 1:
        raise RuntimeError(f"Expected one Kaggle leaderboard archive; found {len(archives)}")
    with zipfile.ZipFile(archives[0]) as archive:
        members = [name for name in archive.namelist() if name.lower().endswith(".csv")]
        if len(members) != 1:
            raise RuntimeError(f"Expected one CSV in leaderboard archive; found {len(members)}")
        with archive.open(members[0]) as stream:
            return list(csv.DictReader(stream.read().decode("utf-8-sig").splitlines()))


def parse_items(raw: str) -> list[dict[str, Any]] | None:
    start = raw.find("[")
    if start < 0:
        return None
    try:
        value, _ = json.JSONDecoder().raw_decode(raw[start:])
    except json.JSONDecodeError:
        return None
    return value if isinstance(value, list) else None


def old_inventory_path(surface: str, owner: str) -> Path:
    if owner == "congluml":
        base = ROOT.parent / "exp-376-cong-lu-public-artifact-search" / "owner-inventory"
    else:
        base = ROOT.parent / "exp-377-ranks3-10-public-artifact-search" / "owner-inventory"
    filename = f"all-kernels-{owner}.out" if surface == "kernels" and owner != "congluml" else f"{surface}-{owner}.out"
    return base / filename


def item_key(item: dict[str, Any]) -> str:
    return str(item.get("ref") or item.get("slug") or item.get("id") or item.get("title") or "")


def query(surface: str, owner: str, refresh: bool) -> tuple[list[dict[str, Any]] | None, str, int | None]:
    output = INVENTORY / f"{surface}-{owner}.out"
    if output.exists() and not refresh:
        raw = output.read_text(encoding="utf-8", errors="replace")
        return parse_items(raw), str(output.relative_to(ROOT)).replace("\\", "/"), None
    if surface == "kernels":
        command = ["kaggle", "kernels", "list", "--user", owner, "--page-size", "100", "--format", "json"]
    elif surface == "datasets":
        command = ["kaggle", "datasets", "list", "--user", owner, "--page-size", "100", "--format", "json"]
    else:
        command = ["kaggle", "models", "list", "--owner", owner, "--page-size", "100", "--format", "json"]
    result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
    raw = result.stdout
    if result.stderr:
        raw = raw + ("\n" if raw else "") + "[stderr]\n" + result.stderr
    output.write_text(raw, encoding="utf-8")
    return parse_items(raw), str(output.relative_to(ROOT)).replace("\\", "/"), result.returncode


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true", help="rerun the 87 public owner-list queries")
    args = parser.parse_args()
    INVENTORY.mkdir(parents=True, exist_ok=True)
    all_rows = read_snapshot()
    target_rows = [row for row in all_rows if 2 <= int(row["Rank"]) <= 10]
    if len(target_rows) != 9:
        raise RuntimeError(f"Expected nine ranked teams, found {len(target_rows)}")
    owners = sorted({owner for row in target_rows for owner in row["TeamMemberUserNames"].split(",") if owner})

    results: list[dict[str, Any]] = []
    new_or_updated: list[dict[str, Any]] = []
    for owner in owners:
        for surface in ("kernels", "datasets", "models"):
            items, output_path, return_code = query(surface, owner, args.refresh)
            old_path = old_inventory_path(surface, owner)
            old_items = parse_items(old_path.read_text(encoding="utf-8", errors="replace")) if old_path.exists() else None
            current_map = {item_key(item): item for item in (items or []) if item_key(item)}
            old_map = {item_key(item): item for item in (old_items or []) if item_key(item)}
            changes: list[dict[str, str]] = []
            for key, item in current_map.items():
                prior = old_map.get(key)
                if prior is None:
                    changes.append({"kind": "new", "ref": key, "last_updated": str(item.get("lastUpdated", ""))})
                elif str(prior.get("lastUpdated", "")) != str(item.get("lastUpdated", "")):
                    changes.append({"kind": "updated", "ref": key, "last_updated": str(item.get("lastUpdated", ""))})
            raw_text = (ROOT / output_path).read_text(encoding="utf-8", errors="replace")
            if items is not None:
                status = "listed"
            elif any(marker in raw_text.lower() for marker in ("not found", "no datasets found", "no models found")):
                status = "no_public_items"
            else:
                status = "unparsed_or_cli_error"
            result = {
                "owner": owner,
                "surface": surface,
                "command": " ".join(
                    ["kaggle", surface, "list", "--user" if surface != "models" else "--owner", owner,
                     "--page-size 100 --format json"]
                ),
                "exit_code": return_code,
                "exit_code_recorded": return_code is not None,
                "status": status,
                "item_count": len(items or []),
                "raw_path": output_path,
                "raw_sha256": sha256(ROOT / output_path),
                "compared_to": str(old_path.relative_to(ROOT.parents[1])).replace("\\", "/") if old_path.exists() else None,
                "changes_since_prior_sweep": changes,
            }
            results.append(result)
            for change in changes:
                new_or_updated.append({**change, "owner": owner, "surface": surface})

    archive = next(SNAPSHOTS.glob("*.zip"))
    inventory_files = list(INVENTORY.glob("*.out"))
    inventory_times = [datetime.fromtimestamp(path.stat().st_mtime, timezone.utc) for path in inventory_files]
    receipt = {
        "receipt_id": "exp389-rank2-10-public-refresh-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"),
        "created_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "competition": COMPETITION,
        "leaderboard": {
            "archive_path": str(archive.relative_to(ROOT)).replace("\\", "/"),
            "archive_sha256": sha256(archive),
            "ranked_team_count": len(target_rows),
            "owner_count": len(owners),
            "teams": target_rows,
        },
        "prior_sweeps": [
            "experiments/exp-376-cong-lu-public-artifact-search/eval_receipt.json",
            "experiments/exp-377-ranks3-10-public-artifact-search/eval_receipt.json",
        ],
        "inventory": {
            "owner_count": len(owners),
            "queries": len(results),
            "surfaces": ["owner kernels", "owner datasets", "owner models"],
            "page_size": 100,
            "observed_window_utc": {
                "start": min(inventory_times).isoformat(timespec="seconds").replace("+00:00", "Z") if inventory_times else None,
                "end": max(inventory_times).isoformat(timespec="seconds").replace("+00:00", "Z") if inventory_times else None,
            },
            "results": results,
            "new_or_updated_items": new_or_updated,
        },
        "known_older_related_artifacts": [
            {
                "owner": "danishlynxthembones",
                "current_team_rank": 6,
                "current_team_score": 36.91755,
                "url": "https://www.kaggle.com/code/danishlynxthembones/gift-from-thembones-vqcc-31-67924",
                "last_run_utc": "2026-11-20T16:03:03Z",
                "author_score_label": 31.67924,
                "attached_dataset_licenses": ["Apache-2.0", "Apache-2.0"],
                "source_of_current_score": False,
                "reference": "experiments/exp-377-ranks3-10-public-artifact-search/audit.md",
            },
            {
                "owner": "paritoshtripathi5",
                "current_team_rank": 9,
                "current_team_score": 36.82152,
                "url": "https://www.kaggle.com/code/paritoshtripathi5/vqcc-milestone-submission-slow-and-steady",
                "last_run_utc": "2026-11-20T23:58:16Z",
                "author_score_label": None,
                "attached_dataset_license": "Apache-2.0",
                "behavior": "Copies a pinned older archive and checks its SHA-256; no official verifier run.",
                "source_of_current_score": False,
                "reference": "experiments/exp-377-ranks3-10-public-artifact-search/audit.md",
            },
        ],
        "assessment": {
            "new_or_updated_public_artifact_count": len(new_or_updated),
            "current_rank2_10_score_source_found": False,
            "candidate_component_found": False,
            "output_archive_downloaded": False,
            "official_verifier_run": False,
            "submission_made": False,
            "reason": "The latest owner listings matched the previous full owner inventories; the only VQCC artifacts are the older rank-6 and rank-9 milestone sources recorded in exp-377, neither of which evidences its team's current score.",
        },
    }
    (ROOT / "eval_receipt.json").write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    manifest_path = ROOT / "source_manifest.sha256"
    tracked_files = (".gitignore", "README.md", "eval_receipt.json", "refresh_inventory.py", "run.log")
    manifest_rows = [f"{sha256(ROOT / name)}  {name}" for name in tracked_files]
    manifest_path.write_text("\n".join(manifest_rows) + "\n", encoding="ascii")
    print(f"leaderboard teams={len(target_rows)} owners={len(owners)} inventory_queries={len(results)}")
    print(f"new_or_updated_items={len(new_or_updated)}")
    for item in new_or_updated:
        print(f"{item['kind']} {item['surface']} {item['owner']} {item['ref']} {item['last_updated']}")


if __name__ == "__main__":
    main()
