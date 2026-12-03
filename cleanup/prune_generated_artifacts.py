from __future__ import annotations

from pathlib import Path


WORKSPACE = Path(r"D:\Code\Kaggle\competitions\Google Quantum AI").resolve()
TARGETS = [
    WORKSPACE / "kaggle" / "staging",
    WORKSPACE / "tmp",
]
EXTENSIONS = {".kmb", ".zip", ".npz", ".qzip", ".kmx", ".kaggle-partial"}


def assert_inside(path: Path, root: Path) -> None:
    path.resolve().relative_to(root)


def main() -> None:
    files: list[Path] = []
    for root in TARGETS:
        root = root.resolve()
        assert_inside(root, WORKSPACE)
        if not root.exists():
            continue
        for path in root.rglob("*"):
            if path.is_file() and path.suffix.lower() in EXTENSIONS:
                assert_inside(path, root)
                files.append(path)

    total = sum(path.stat().st_size for path in files)
    print(f"deleting {len(files)} files ({total / 1024**3:.2f} GiB)")
    for path in files:
        path.unlink()
    print("remaining:", sum(1 for root in TARGETS for path in root.rglob("*") if path.is_file() and path.suffix.lower() in EXTENSIONS))


if __name__ == "__main__":
    main()
