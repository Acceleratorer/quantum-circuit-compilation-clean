"""Audit released generator archives without executing their source."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def sha256(path: Path) -> str:
    return hashlib.file_digest(path.open("rb"), "sha256").hexdigest()


def audit(task: str, root: Path) -> dict:
    recipe_files = sorted(root.rglob("RECIPE.json"))
    recipe = json.loads(recipe_files[0].read_text(encoding="utf-8")) if len(recipe_files) == 1 else None
    circuit_files = sorted(
        p.relative_to(root).as_posix()
        for p in root.rglob("*")
        if p.is_file() and p.suffix.lower() in {".kmb", ".kmx"}
    )
    recipe_circuit_inputs = []
    if recipe:
        for item in recipe.get("repo_inputs", []):
            path = str(item.get("path", ""))
            if Path(path).suffix.lower() in {".kmb", ".kmx"}:
                recipe_circuit_inputs.append(path)
    return {
        "task": task,
        "root": str(root),
        "archive_sha256": sha256(root / ".." / (root.name + ".tar.gz")) if (root / ".." / (root.name + ".tar.gz")).is_file() else None,
        "has_build_entry": (root / "build.py").is_file(),
        "recipe_count": len(recipe_files),
        "compiled_circuit_files_in_archive": circuit_files,
        "compiled_circuit_recipe_inputs": recipe_circuit_inputs,
        "source_owned_build_claim": not circuit_files and not recipe_circuit_inputs,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dqi", type=Path, required=True)
    parser.add_argument("--chemistry", type=Path, required=True)
    parser.add_argument("--invsqrt", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    result = {
        "experiment": "exp-104",
        "status": "PASS",
        "archives": {
            "dqi": audit("dqi", args.dqi),
            "chemistry": audit("chemistry", args.chemistry),
            "invsqrt": audit("invsqrt", args.invsqrt),
        },
    }
    result["status"] = "PASS" if all(v["source_owned_build_claim"] for v in result["archives"].values()) else "REVIEW_REQUIRED"
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
