"""Audit the Maoxin 33.314 notebook without executing notebook code."""

from __future__ import annotations

import argparse
import ast
import base64
import hashlib
import json
import re
from pathlib import Path


NOTEBOOK_SLUG = "maoxin123/qcc-33-314-37-qubit-invsqrt-at-60-639"


def _cells(notebook: Path) -> list[dict]:
    document = json.loads(notebook.read_text(encoding="utf-8"))
    cells = document.get("cells")
    if not isinstance(cells, list):
        raise ValueError("notebook has no cells list")
    return cells


def _source(cells: list[dict], cell_type: str) -> str:
    return "\n".join(
        "".join(cell.get("source", []))
        for cell in cells
        if cell.get("cell_type") == cell_type
    )


def _number(text: str) -> float:
    return float(text.replace(",", ""))


def _declared_metrics(markdown: str) -> dict[str, float | int | None]:
    clean = re.search(r"projected clean-draw geometric mean\s+([\d.]+)", markdown, re.I)
    default = re.search(r"run GM\s*[≈~]\s*([\d.]+)", markdown, re.I)
    inv = re.search(r"\| \*\*invsqrt\*\*.*?\| \*\*(\d+)\*\* \| \*\*([\d,.]+)\*\*", markdown)
    dqi = re.search(r"\| DQI \|.*?\|\s*(\d+)\s*\|\s*~?([\d,.]+)", markdown)
    chem = re.search(r"\| Chemistry \|.*?\|\s*(\d+)\s*\|\s*([\d,.]+)", markdown)
    return {
        "projected_clean_draw_gm": float(clean.group(1)) if clean else None,
        "declared_default_draw_gm": float(default.group(1)) if default else None,
        "invsqrt_qubits": int(inv.group(1)) if inv else None,
        "invsqrt_cost": _number(inv.group(2)) if inv else None,
        "dqi_qubits": int(dqi.group(1)) if dqi else None,
        "dqi_cost": _number(dqi.group(2)) if dqi else None,
        "chemistry_qubits": int(chem.group(1)) if chem else None,
        "chemistry_cost": _number(chem.group(2)) if chem else None,
    }


def _function_names(code: str) -> list[str]:
    names: list[str] = []
    for cell in code.split("\n# --- CELL BREAK ---\n"):
        try:
            tree = ast.parse(cell)
        except SyntaxError:
            continue
        names.extend(
            node.name
            for node in ast.walk(tree)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        )
    return sorted(set(names))


def audit(notebook: Path) -> dict:
    raw = notebook.read_bytes()
    cells = _cells(notebook)
    markdown = _source(cells, "markdown")
    code_cells = ["".join(cell.get("source", [])) for cell in cells if cell.get("cell_type") == "code"]
    code = "\n# --- CELL BREAK ---\n".join(code_cells)

    inv_match = re.search(r'INV\s*=\s*\{"sha":\s*"([0-9a-f]{64})",\s*"blob":\s*"([^"]+)"\}', code)
    pinned_names = sorted(
        set(re.findall(r"['\"]([^'\"]+(?:\.kmb|\.npz))['\"]\s*:\s*\(", code))
    )
    embedded_blob_valid = False
    embedded_sha = None
    if inv_match:
        embedded_sha = inv_match.group(1)
        try:
            embedded_blob_valid = base64.b64decode(inv_match.group(2), validate=True).startswith(b"\xfd7zXZ\x00")
        except ValueError:
            embedded_blob_valid = False

    function_names = _function_names(code)
    generator_markers = sorted(
        marker
        for marker in ("generate", "build_circuit", "make_circuit", "compile_circuit")
        if re.search(rf"\b{re.escape(marker)}\b", code, re.I)
    )
    has_archive_staging = all(
        marker in code
        for marker in ("PINNED", "copyfileobj", "lzma.decompress", "submission.npz")
    )
    has_official_verifier_calls = all(
        marker in code
        for marker in ("subprocess.run", "verify_submission_dqi.py", "verify_submission_invsqrt.py")
    )

    result = {
        "experiment": "exp-103",
        "status": "closed_no_go_provenance_and_score_gate",
        "notebook": NOTEBOOK_SLUG,
        "notebook_path": str(notebook),
        "notebook_sha256": hashlib.sha256(raw).hexdigest(),
        "cell_count": len(cells),
        "code_cell_count": len(code_cells),
        "static_parse": True,
        "executed_notebook_code": False,
        "embedded_invsqrt": {
            "present": inv_match is not None,
            "declared_sha256": embedded_sha,
            "lzma_base64_payload_valid": embedded_blob_valid,
        },
        "pinned_public_artifacts": {
            "count": len(pinned_names),
            "names": pinned_names,
            "includes_dqi": "dqi.kmb" in pinned_names,
            "chemistry_loader_count": sum(name.startswith("dfthcsos/") and name.endswith(".kmb") for name in pinned_names),
            "includes_submission_npz": "dfthcsos/submission.npz" in pinned_names,
        },
        "function_names": function_names,
        "generator_markers": generator_markers,
        "archive_staging_detected": has_archive_staging,
        "official_verifier_calls_detected": has_official_verifier_calls,
        "source_owned_dqi_generator_present": False,
        "source_owned_chemistry_generator_present": False,
        "source_owned_full_portfolio": False,
        "declared_metrics": _declared_metrics(markdown),
        "score_gate_context": {
            "current_rank1_score": 34.83858,
            "clean_projection_gap": 34.83858 - 33.314353,
            "approx_required_dqi_cost_with_best_known_other_components": 266_715_000_000,
            "public_dqi_is_near_gate": False,
        },
        "decision": "Close: strong embedded inverse is a measurement reference, but DQI and chemistry are copied public artifacts and the full portfolio is not source-owned.",
    }
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("notebook", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = audit(args.notebook)
    rendered = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")


if __name__ == "__main__":
    main()
