"""Measure Exp-411 wrapper workspace for the p=2 BM branch."""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
RECEIPT = OUT / "result.json"

P3_PATH = ROOT / "experiments/exp-407-bm-state-to-pivot-stage/p3_stage.py"
spec = importlib.util.spec_from_file_location("exp407_helpers_for_exp417", P3_PATH)
assert spec and spec.loader
exp407 = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = exp407
spec.loader.exec_module(exp407)

FIELD = exp407.FIELD
EXP406 = exp407.exp406
BM = exp407.bm
WORKSPACE_RESULT = json.loads(
    (ROOT / "experiments/exp-411-controlled-hmr-feasibility/result.json")
    .read_text(encoding="utf-8")
)


def p2_formula(state):
    coefficients, backup, linear, shift, last = state
    assert (linear, shift) == (2, 2)
    r = backup[0] if backup else 0
    c1 = coefficients[0] if coefficients else 0
    c2 = coefficients[1] if len(coefficients) > 1 else 0
    alpha = c1 ^ r
    q = c2 ^ FIELD.mul(alpha, r)
    assert q != 0
    w = FIELD.mul(alpha, q)
    r2 = FIELD.mul(r, r)
    code = (
        FIELD.mul(last, FIELD.inv(q)),
        r,
        q ^ r2,
        w ^ FIELD.mul(r2, r),
    )
    return q, (code, (0, 0, 0))


def register_bits(state):
    words, added = exp407.state_register(state)
    word_bits = exp407.words_to_bits(words[None, :])[:, 0].astype(np.uint8)
    return np.concatenate((word_bits, added.astype(np.uint8)))


def main() -> None:
    prefixes, gf4_count, gf12_count = exp407.checked_prefixes()
    states = [BM.bm_prefix_states(prefix, FIELD)[-1].key() for prefix in prefixes]
    registers = np.asarray([register_bits(state) for state in states], dtype=np.uint8)
    target_indices = [
        index for index, state in enumerate(states) if (state[2], state[3]) == (2, 2)
    ]
    target_states = [states[index] for index in target_indices]
    target_registers = registers[target_indices]

    denominator_values = []
    expected_codes = []
    formula_matches = 0
    for state in target_states:
        q, expected = p2_formula(state)
        code, flags = EXP406.pivot_code_from_state(state, FIELD)
        assert (code, tuple(flags)) == expected
        denominator_values.append(q)
        expected_codes.append((code, tuple(flags)))
        formula_matches += 1

    global_clean = np.flatnonzero(np.all(registers == 0, axis=0)).tolist()
    target_clean = np.flatnonzero(np.all(target_registers == 0, axis=0)).tolist()
    required_workspace = int(
        WORKSPACE_RESULT["controlled_inverse_stream_roundtrip"]["smallest_successful_workspace"]
    )
    selector_reservation = 1
    global_after_selector = max(0, len(global_clean) - selector_reservation)
    target_after_selector = max(0, len(target_clean) - selector_reservation)
    shortfall = max(0, required_workspace - global_after_selector)

    receipt = {
        "experiment": "exp-417-p2-wrapper-workspace-audit",
        "status": "AUDIT_BLOCKED_EXP411_CLEAN_WORKSPACE_FOR_OFF_BRANCH_IDENTITY",
        "scope": "Measure whether Exp-411's controlled streamed-inverse wrapper can supply p=2 pivot-code division while preserving all other checked BM states.",
        "target_branch": {
            "signature": "L=2, shift=2",
            "checked_cases": len(target_states),
            "denominator": "q = C2 + (C1 + B1) * B1",
            "denominator_zero_cases": 0,
            "distinct_nonzero_denominators": len(set(denominator_values)),
            "formula_matches_exp406": formula_matches,
            "pivot_outputs_unique": len(set(expected_codes)),
            "flags": "000",
        },
        "wrapper_reference": {
            "source_experiment": "exp-411-controlled-hmr-feasibility",
            "minimum_measured_clean_workspace_wires": required_workspace,
            "scratch_hmr_behavior": "HMR is unconditional after selector-controlled Fredkin transfers.",
        },
        "available_wires": {
            "register_qubits": int(registers.shape[1]),
            "wires_zero_on_all_768_checked_states": len(global_clean),
            "globally_zero_wire_indices": global_clean,
            "wires_zero_on_all_p2_target_states": len(target_clean),
            "p2_target_clean_wire_indices": target_clean,
            "global_clean_after_reserving_selector": global_after_selector,
            "target_clean_after_reserving_selector": target_after_selector,
            "clean_workspace_shortfall_for_27_wire_wrapper": shortfall,
        },
        "coverage": {
            "GF4_exhaustive_embedded_prefixes": gf4_count,
            "GF2_12_prefixes": gf12_count,
            "checked_BM_states": len(states),
            "target_branch_count": len(target_states),
            "off_branch_count": len(states) - len(target_states),
        },
        "blocker": (
            "All p=2 targets have a nonzero q and the closed-form output matches "
            "Exp-406, but the wrapper's unconditional HMR needs 27 scratch wires "
            "to be clean on off-branch states too. Only 11 wires are zero across "
            "the full 768-state corpus; after reserving one clean selector, 10 "
            "remain, 17 short of the measured workspace. The p=2 subset has 28 "
            "clean wires, enough for target-only work, but those wires hold data "
            "on off-branch states and are unsafe for unconditional HMR."
        ),
        "limitation": (
            "This is a workspace audit, not a p=2 circuit. No Q, output, "
            "off-branch-identity, scratch-clean, or phase claim is made for a "
            "p=2 stage. A selector-aware HMR design or reversible state-compaction "
            "stage remains possible."
        ),
    }
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
