"""Audit whether the seven Q78 BM branch circuits compose as-is."""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
EXP393 = ROOT / "experiments/exp-393-dqi-state-oracle"
EXP401 = ROOT / "experiments/exp-401-p0-qnonzero"
ARITH = ROOT / "src/dqi/pro_q2_897/exp/arithmetic"
RECEIPT = OUT / "result.json"
sys.path.insert(0, str(ARITH))

import kickmix as km

sys.modules["circ"] = km
sys.path.insert(0, str(ROOT / "experiments/exp-393-dqi-state-oracle"))
sys.path.insert(0, str(ROOT / "experiments/exp-045"))
import division_schedule as ds
from bm_state_model import GF2Field


FIELD = GF2Field(12, 0x1053)
BRANCHES = (
    ("p0_q0_w0", EXP393 / "pivot_state_p0_q0w0.py", EXP393 / "pivot_state_p0_q0w0.json"),
    ("p0_q0_wnz", EXP393 / "pivot_state_p0_q0wnz_exp400.py", EXP393 / "pivot_state_p0_q0wnz_exp400.json"),
    ("p0_qnonzero", EXP401 / "p0_qnonzero_branch.py", EXP401 / "result.json"),
    ("p1", EXP393 / "pivot_state_p1.py", EXP393 / "pivot_state_p1.json"),
    ("p2", EXP393 / "pivot_state_p2.py", EXP393 / "pivot_state_p2.json"),
    ("p3", EXP393 / "pivot_state_p3.py", EXP393 / "pivot_state_p3.json"),
    ("p4", EXP393 / "pivot_state_p4.py", EXP393 / "pivot_state_p4.json"),
)


def load_p0_qnonzero_module():
    path = EXP401 / "p0_qnonzero_branch.py"
    spec = importlib.util.spec_from_file_location("exp401_p0_qnonzero", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def probe_exp401_off_branch() -> dict:
    module = load_p0_qnonzero_module()
    circuit, words, added, peak_workspace = module.branch_circuit()
    raw = np.asarray([[1, 1, 1, 1]], dtype=np.uint16)
    expected_code, expected_flags = module.pivot.encode_values(raw, FIELD)
    q = int(expected_code[0, 2]) ^ FIELD.mul(int(expected_code[0, 1]), int(expected_code[0, 1]))
    w = int(expected_code[0, 3]) ^ FIELD.mul(
        FIELD.mul(int(expected_code[0, 1]), int(expected_code[0, 1])),
        int(expected_code[0, 1]),
    )
    assert tuple(int(x) for x in expected_flags[0]) == (0, 0, 0)
    assert q == 0 and w == 0

    simulator = km.Simulator(batch_size=1, seed=4042026, debug_print=False)
    simulator.use_same_registers_as(circuit)
    input_wires = km.array([qubit for word in words for qubit in word])
    simulator.write_across_shots(input_wires, ds.words_to_bits(raw))
    simulator.do(circuit)
    actual_words = ds.bits_to_words(simulator.read_across_shots(input_wires))[0]
    actual_extra = np.asarray(simulator.read_across_shots(added), dtype=np.uint8).T[0]
    expected_extra = np.zeros(30, dtype=np.uint8)
    expected_extra[27:30] = expected_flags[0]
    return {
        "input_raw_prefix": [1, 1, 1, 1],
        "derived_branch": {"p": 0, "q": q, "w": w},
        "expected_pivot_code": [int(value) for value in expected_code[0]],
        "actual_words_after_exp401": [int(value) for value in actual_words],
        "expected_pivot_flags": [int(value) for value in expected_flags[0]],
        "actual_added_bits_nonzero": [int(i) for i in np.flatnonzero(actual_extra)],
        "matches_pivot_code_off_branch_extension": bool(
            np.array_equal(actual_words, expected_code[0])
            and np.array_equal(actual_extra, expected_extra)
        ),
        "peak_qubits": int(circuit.num_qubits),
        "peak_borrowed_workspace": int(peak_workspace),
    }


def main() -> None:
    receipt_rows = []
    repeated_prefix = {}
    for name, source_path, receipt_path in BRANCHES:
        source = source_path.read_text(encoding="utf-8")
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
        repeated_prefix[name] = "pivot.guarded_ratio(" in source
        receipt_rows.append(
            {
                "branch": name,
                "status": receipt["status"],
                "peak_qubits": receipt["resources"]["peak_qubits"],
                "static_paid_toffolis": receipt["resources"]["static_paid_toffolis"],
                "rebuilds_pivot_ratio_prefix": repeated_prefix[name],
            }
        )

    qnz_source = (EXP401 / "p0_qnonzero_branch.py").read_text(encoding="utf-8")
    probe = probe_exp401_off_branch()
    result = {
        "experiment": "exp-404-bm-branch-composition-audit",
        "status": "BLOCKED_COMPOSITION_NOT_VERIFIED",
        "assessment": (
            "The seven Q78 receipts establish separate branch-domain rewrites, not a composed map. "
            "Every source rebuilds the pivot-ratio prefix, so concatenating full circuits repeats "
            "an encoder whose input contract is the original 48-bit prefix. The p0,q!=0 rewrite "
            "also divides and streams the inverse of q without a q=0 extension."
        ),
        "branch_receipts": receipt_rows,
        "source_audit": {
            "all_seven_rebuild_pivot_ratio_prefix": all(repeated_prefix.values()),
            "exp401_has_unconditional_divide_by_q": (
                "ds.divide_in_place(builder, words[3], words[2], workspace)" in qnz_source
            ),
            "exp401_has_unconditional_streamed_inverse_of_q": (
                "inverse_stream_forward(inverse_work, words[2])" in qnz_source
            ),
        },
        "measured_off_branch_probe": probe,
        "required_next_decomposition": [
            "Build the all-domain pivot-ratio prefix exactly once.",
            "Extract branch suffixes and make their selectors mutually exclusive, preserving a clean control on every non-selected branch.",
            "Replace the p0,q!=0 denominator path with a reversible q=0-safe extension or prove a controlled-divider schedule that still fits Q78.",
            "Verify all seven branch classes plus off-branch clean wires and zero phase before claiming a complete map.",
        ],
        "composite_resources": None,
        "limitations": [
            "No seven-way Q78 composite was built or claimed.",
            "The off-branch probe checks Exp-401 against the shared pivot-code extension on one deterministic q=0 input; it is not an exhaustive proof.",
        ],
    }
    RECEIPT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
