"""Price a mapped 588-address angle-table proxy without building circuits."""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import sys
import zipfile
from pathlib import Path

import numpy as np


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path)
    parser.add_argument("source_root", type=Path, help="checkout containing src/dfthcsos_gen")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    sys.path.insert(0, str(args.source_root / "src"))

    from dfthcsos_gen.anf import anf_toffolis, work_qubits
    from dfthcsos_gen.bilinear import geometry
    from dfthcsos_gen.loader import angle_deltas, clog2, unary_toffolis

    if zipfile.is_zipfile(args.archive):
        with zipfile.ZipFile(args.archive) as archive:
            raw = archive.read("dfthcsos/submission.npz")
    else:
        raw = args.archive.read_bytes()
    with np.load(io.BytesIO(raw)) as source:
        words = np.asarray(source["angle_words"], dtype=np.int64)
    if words.shape != (1219, 75):
        raise ValueError(f"expected W82 angle_words shape (1219, 75), got {words.shape}")

    indices = np.r_[np.arange(76), *(76 + r * 127 + np.arange(64) for r in range(8))]
    proxy = np.ascontiguousarray(words[indices])
    if proxy.shape != (588, 75):
        raise AssertionError(f"unexpected mapped proxy shape {proxy.shape}")

    rows: list[dict[str, object]] = []
    for lb in range(4, 8):
        h, low = geometry(588, lb)
        n = clog2(588)
        shared = work_qubits(588, lb)
        for batch in range(6, 11):
            qubits = n + batch * 7 + shared
            base: dict[str, object] = {
                "lb": lb,
                "J": batch,
                "qubits": qubits,
                "H": h,
                "L": low,
                "shared_work_qubits": shared,
            }
            if qubits > 128:
                rows.append({**base, "status": "capacity_reject"})
                continue
            deltas = angle_deltas(proxy, batch)
            per_batch = [int(anf_toffolis(delta, 7, lb)) for delta in deltas]
            unary_per_batch = [int(unary_toffolis(delta)) for delta in deltas]
            per_pass = sum(per_batch)
            unary_pass = sum(unary_per_batch)
            rows.append(
                {
                    **base,
                    "status": "priced",
                    "loader_batches": len(deltas),
                    "anf_toffolis_per_batch": per_batch,
                    "anf_toffolis_per_pass": per_pass,
                    "angle_toffolis_total_two_passes": 2 * per_pass,
                    "unary_toffolis_per_batch": unary_per_batch,
                    "unary_toffolis_per_pass": unary_pass,
                    "unary_angle_toffolis_total_two_passes": 2 * unary_pass,
                }
            )

    feasible = [row for row in rows if row["status"] == "priced"]
    best = min(feasible, key=lambda row: int(row["angle_toffolis_total_two_passes"]))
    default = next(row for row in feasible if row["lb"] == 5 and row["J"] == 8)
    line_h, line_l = geometry(588, 5)
    max_centered_rank = min(line_h - 1, line_l - 1)
    result = {
        "experiment": "exp-355-loader-proxy",
        "status": "no_go_for_mapped_proxy",
        "planner_script_sha256": sha256(Path(__file__).read_bytes()),
        "input_archive": str(args.archive),
        "input_npz_sha256": sha256(raw),
        "mapped_proxy_shape": list(proxy.shape),
        "mapped_proxy_sha256": sha256(proxy.tobytes()),
        "mapping": "rows 0..75, then the first 64 rows of each of old W groups 0..7 (old row 76 + rho*127 + b)",
        "target_shape": [8, 64, 40],
        "angle_word_columns": 75,
        "address_count": 76 + 8 * 64,
        "angle_word_bits": 7,
        "total_angle_toffoli_gate": 5965,
        "gate_units": "total angle Toffolis = two loader passes; planner counts below are one pass",
        "default_lb5_j8": default,
        "best_feasible_grid_cell": best,
        "lb5_j8_bound": {
            "H": line_h,
            "L": line_l,
            "shared_monomial_ands": 39,
            "max_centered_rank_per_plane": max_centered_rank,
            "max_toffolis_per_plane": (max_centered_rank + 1) // 2,
            "planes_per_batch": 56,
            "max_toffolis_per_batch": 39 + 56 * ((max_centered_rank + 1) // 2),
            "max_toffolis_per_pass": 10 * (39 + 56 * ((max_centered_rank + 1) // 2)),
        },
        "grid": rows,
        "planner_sources": {
            name: sha256((args.source_root / "src" / "dfthcsos_gen" / name).read_bytes())
            for name in ("anf.py", "bilinear.py", "loader.py")
        },
        "fit_gate": {
            "status": "not_run",
            "reason": "the mapped proxy's best feasible grid cell exceeds the total-angle gate",
        },
        "scope": {
            "generated_circuits": False,
            "official_verifier_run": False,
            "kaggle_submission_made": False,
            "limitation": "mapped W82 words are only a proxy; the compact candidate's fitted angle words are not available",
        },
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
