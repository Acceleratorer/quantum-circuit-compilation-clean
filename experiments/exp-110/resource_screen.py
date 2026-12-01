#!/usr/bin/env python3
"""Static ABI/resource screen for exp-110.

This intentionally does not build a circuit. It hashes the three source
modules, counts primitive calls with the Python AST, and records the documented
repair credit against the current DQI gate.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
from pathlib import Path

FILES = ("dqi_zn_pdl2.py", "dqi_z2_pdr.py", "dqi_int_pdrfix.py")
FUNCTIONS = (
    "p_parts", "convs_shift", "lower_forward", "lower_inverse_sbi",
    "lower_inverse_ai", "route_block_T", "lower_payload", "cg_part",
)
PRIMITIVES = (
    "ccx", "ccz", "cx", "cswap", "init_and", "del_and", "hmr",
    "alloc_qubits", "alloc_bits", "mul_xor0", "erase_product",
    "rank_update", "erase_acc", "fan_in", "fan_out",
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def call_name(node: ast.Call) -> str | None:
    fn = node.func
    if isinstance(fn, ast.Name):
        return fn.id
    if isinstance(fn, ast.Attribute):
        return fn.attr
    return None


def count_calls(tree: ast.AST) -> dict[str, int]:
    out = {name: 0 for name in PRIMITIVES}
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            name = call_name(node)
            if name in out:
                out[name] += 1
    return out


def function_counts(tree: ast.Module) -> dict[str, dict[str, int]]:
    result: dict[str, dict[str, int]] = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in FUNCTIONS:
            result[node.name] = count_calls(node)
    return result


def source_record(root: Path) -> dict[str, object]:
    result: dict[str, object] = {}
    for name in FILES:
        path = root / name
        text = path.read_text(encoding="utf-8")
        tree = ast.parse(text, filename=str(path))
        result[name] = {
            "sha256": sha256(path),
            "bytes": path.stat().st_size,
            "lines": len(text.splitlines()),
            "module_primitive_calls": count_calls(tree),
            "function_primitive_calls": function_counts(tree),
        }
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-dir", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    src = args.source_dir.resolve()
    files = source_record(src)

    baseline_mean_t = 359_300.734
    tie_gate_bill = 257_362_135_701.191
    current_bill = 339_035_243_514.0
    required_reduction_t = 57_861
    documented_repair_t_per_block_direction = 4
    generous_blocks = 8
    directions = 2
    direct_credit = documented_repair_t_per_block_direction * generous_blocks * directions

    receipt = {
        "experiment": "exp-110",
        "status": "CLOSED_NO_GO_FULL_BUILD",
        "source_dir": str(src),
        "files": files,
        "baseline": {
            "native_mean_t": baseline_mean_t,
            "common_r_bill": current_bill,
            "tie_gate": tie_gate_bill,
            "required_reduction_t": required_reduction_t,
        },
        "documented_resource": {
            "repair_credit_t_per_block_direction_two_payloads": documented_repair_t_per_block_direction,
            "generous_block_count": generous_blocks,
            "directions": directions,
            "generous_direct_credit_t": direct_credit,
            "fraction_of_required_reduction": direct_credit / required_reduction_t,
        },
        "abi_scope": [
            "ordinary", "single_gap", "double_gap", "forward", "reverse",
            "payload_heads", "q0_q1", "beta_source_chart", "gap_flags",
            "gauge_carrier", "phase_debt", "normalization_restoration",
            "scratch_allocation_repayment",
        ],
        "decision": "synthetic_probe_only",
        "reason": "The source ABI is explicit, but documented direct savings are orders of magnitude below the gate and one adjacent double-gap law remains un-repaired.",
        "next_step": "Build a small synthetic n=8/7 probe covering both directions and all gap classes; require five-digit measured savings before any full build.",
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
