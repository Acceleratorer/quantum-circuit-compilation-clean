from __future__ import annotations

import argparse
import contextlib
import hashlib
import io
import itertools
import json
import pathlib
import re
import shutil
import types


NOTEBOOK_SHA256 = "5495f1a6506216ad7248ddf41d2695270d14914a9165647c35f5fe3ab002df0c"
CARRY_AUDIT_SHA256 = "942a3f9dd1eccdea0f9f0d57a9f3a3fc626f4818ae775f836418b31a59808b15"
PARENT_ARCHIVE_SHA256 = "5835ea266ef2aa13c3bbc91cea97286490e1a01e1c4a62712b4fcf5a19b93a8f"
EXPECTED_INTERMEDIATES = {
    9: "9b6fc658b5d051784c07a81ae613939778c35a05647e8e09f80ca6fbe9670bb0",
    18: "1cfa2a721d0c22676dfacfcb7e72eb68e003c2a398308d2e90f82ad2a2f49e3f",
    26: "c821176aab85ad06070ca202c02bc91e0e0747f5c20cdcd89730e6c2b361481e",
}
CELLS = (6, 8, 9, 11, 13, 15, 17, 18, 20, 22, 26)


def sha256(path: pathlib.Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Rebuild Atakan's c821 InvSqrt candidate from its pinned public notebook cells."
    )
    parser.add_argument("--notebook", type=pathlib.Path, required=True)
    parser.add_argument("--carry-output", type=pathlib.Path, required=True)
    parser.add_argument("--competition-root", type=pathlib.Path, required=True)
    parser.add_argument(
        "--output",
        type=pathlib.Path,
        default=pathlib.Path(__file__).with_name("invsqrt.kmb"),
    )
    args = parser.parse_args()

    notebook_path = args.notebook.resolve()
    carry_output = args.carry_output.resolve()
    competition_root = args.competition_root.resolve()
    output_path = args.output.resolve()

    if sha256(notebook_path) != NOTEBOOK_SHA256:
        raise SystemExit("The downloaded public notebook does not match its pinned SHA-256.")
    carry_audit = carry_output / "carry_audit.json"
    parent_archive = carry_output / "submission.zip"
    if sha256(carry_audit) != CARRY_AUDIT_SHA256:
        raise SystemExit("The carry audit receipt does not match its pinned SHA-256.")
    if sha256(parent_archive) != PARENT_ARCHIVE_SHA256:
        raise SystemExit("The carry V4 archive does not match its pinned SHA-256.")

    notebook = json.loads(notebook_path.read_text(encoding="utf-8"))
    cells = notebook.get("cells", [])
    if len(cells) <= max(CELLS):
        raise SystemExit("The pinned notebook does not contain the required cells.")

    class DummyAxis:
        def __getattr__(self, name: str):
            return lambda *args, **kwargs: None

    class DummyPlot:
        def subplots(self, *args, **kwargs):
            return None, DummyAxis()

    namespace = {
        "repo": pathlib.Path.cwd(),
        "product": itertools.product,
        "np": types.SimpleNamespace(arange=range),
        "plt": DummyPlot(),
        "pd": types.SimpleNamespace(DataFrame=lambda *args, **kwargs: None),
        "display": lambda *args, **kwargs: None,
    }
    intermediate_hashes: dict[int, str] = {}
    output = io.StringIO()

    for index in CELLS:
        source = "".join(cells[index].get("source", []))
        if index == 6:
            source = source.replace("import pandas as pd\n", "")
            source = source.replace("import matplotlib.pyplot as plt\n", "")
            source = source.replace("from IPython.display import display\n", "")
            source = source.replace(
                'INPUT = Path("/kaggle/input")',
                f"INPUT = Path({carry_output.as_posix()!r})",
            )
            source = source.replace(
                'OUT = Path("/kaggle/working")',
                f"OUT = Path({output_path.parent.as_posix()!r})",
            )
            source = re.sub(
                r"competition = next\(.*?\n\)\n",
                f"competition = Path({competition_root.as_posix()!r})\n",
                source,
                flags=re.S,
            )
        if index == 11:
            source = source.split("fig,ax = plt.subplots", 1)[0]

        with contextlib.redirect_stdout(output):
            exec(compile(source, f"atakan_public_notebook_cell_{index}", "exec"), namespace)

        if index in EXPECTED_INTERMEDIATES:
            intermediate_hashes[index] = sha256(namespace["inverse_path"])
            if intermediate_hashes[index] != EXPECTED_INTERMEDIATES[index]:
                raise SystemExit(f"Unexpected intermediate hash after source cell {index}.")

    candidate = namespace["inverse_path"]
    if sha256(candidate) != EXPECTED_INTERMEDIATES[26]:
        raise SystemExit("The generated c821 circuit hash does not match the source manifest.")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if output_path.exists():
        if sha256(output_path) != EXPECTED_INTERMEDIATES[26]:
            raise SystemExit("Refusing to overwrite an output with a different hash.")
    else:
        shutil.copy2(candidate, output_path)

    sys_path = str(competition_root / "kickmix")
    import sys

    sys.path.insert(0, sys_path)
    import kickmix as km

    circuit = km.Circuit.from_file(str(output_path), format="kmb")
    stats = circuit.operation_statistics()
    print(
        json.dumps(
            {
                "status": "PASS_REBUILD_EXACT_SOURCE_HASH",
                "output": str(output_path),
                "sha256": sha256(output_path),
                "bytes": output_path.stat().st_size,
                "qubits": circuit.num_qubits,
                "instructions": stats.num_instructions,
                "toffoli_like": stats.num_toffoli_like,
                "intermediate_hashes": {
                    str(key): value for key, value in intermediate_hashes.items()
                },
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
