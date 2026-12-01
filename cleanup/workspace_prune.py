"""Prune reproducible Kaggle build artifacts with a hash manifest.

Default mode is a dry run. Use --apply only after reviewing the manifest.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
from pathlib import Path

ARTIFACT_SUFFIXES = {".kmb", ".kmx", ".npz", ".zip", ".xz", ".gz", ".tar"}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def under(path: Path, roots: list[Path]) -> bool:
    return any(path == root or root in path.parents for root in roots)


def main() -> int:
    here = Path(__file__).resolve()
    default_root = here.parents[3]
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=default_root)
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    root = args.root.resolve()
    manifest = (args.manifest or here.with_name("2026-12-01-workspace-prune-manifest.json")).resolve()

    protected = [
        root / "tmp/github_publish",
        root / "kaggle/staging/source-dqi_source",
        root / "kaggle/staging/source-chemistry_source",
        root / "kaggle/staging/source-isr_source",
        root / "kaggle/staging/dqi-v156-src",
        root / "kaggle/staging/output-dziya-31",  # best complete D80 source snapshot
        root / "kaggle/staging/official_dfthcsos",
        root / "kaggle/staging/competition-runtime",
    ]
    protected = [p.resolve() for p in protected if p.exists()]
    scan_roots = [root / "kaggle/staging", root / "kaggle/scout", root / "tmp"]
    files: list[Path] = []
    for scan_root in scan_roots:
        if not scan_root.exists():
            continue
        for path in scan_root.rglob("*"):
            if path.is_file() and path.suffix.lower() in ARTIFACT_SUFFIXES and not under(path, protected):
                files.append(path)

    cache_dirs = [
        path
        for path in root.rglob("__pycache__")
        if path.is_dir() and not under(path, protected)
    ]
    entries = []
    for path in files:
        row = {
            "kind": "file",
            "path": path.relative_to(root).as_posix(),
            "bytes": path.stat().st_size,
            "reason": "reproducible build/download artifact outside protected roots",
        }
        if args.apply:
            row["sha256"] = sha256(path)
        entries.append(row)
    for path in cache_dirs:
        size = sum(p.stat().st_size for p in path.rglob("*") if p.is_file())
        entries.append(
            {
                "kind": "directory",
                "path": path.relative_to(root).as_posix(),
                "bytes": size,
                "reason": "Python bytecode cache",
            }
        )

    total = sum(int(row["bytes"]) for row in entries)
    report = {
        "mode": "apply" if args.apply else "dry-run",
        "root": str(root),
        "protected_roots": [str(p) for p in protected],
        "entry_count": len(entries),
        "total_bytes": total,
        "entries": entries,
    }
    manifest.parent.mkdir(parents=True, exist_ok=True)
    manifest.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    if args.apply:
        for path in files:
            path.unlink()
        for path in cache_dirs:
            shutil.rmtree(path)

    print(json.dumps({"mode": report["mode"], "manifest": str(manifest), "entries": len(entries), "bytes": total, "gib": round(total / 1024**3, 3)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
