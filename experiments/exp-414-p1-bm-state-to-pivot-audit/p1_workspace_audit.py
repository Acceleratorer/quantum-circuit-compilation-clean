"""Audit p=1 controlled-inverse workspace against the 768 BM-state corpus."""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np


sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
P3_PATH = ROOT / "experiments/exp-407-bm-state-to-pivot-stage/p3_stage.py"
EXP411_RECEIPT = ROOT / "experiments/exp-411-controlled-hmr-feasibility/result.json"
spec = importlib.util.spec_from_file_location("exp407_helpers_for_exp414", P3_PATH)
assert spec and spec.loader
exp407 = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = exp407
spec.loader.exec_module(exp407)


def register_bits(state_key) -> np.ndarray:
    words, added = exp407.state_register(state_key)
    word_bits = ((words[:, None] >> np.arange(12, dtype=np.uint16)) & 1).reshape(-1)
    return np.concatenate([word_bits.astype(np.uint8), added])


def main() -> None:
    prefixes, gf4_count, gf12_count = exp407.checked_prefixes()
    states = [exp407.bm.bm_prefix_states(prefix, exp407.FIELD)[-1].key()
              for prefix in prefixes]
    registers = np.asarray([register_bits(state) for state in states], dtype=np.uint8)
    target_mask = np.asarray([(state[2], state[3]) == (3, 1) for state in states])
    targets = [state for state in states if (state[2], state[3]) == (3, 1)]
    target_c3 = [state[0][2] if len(state[0]) > 2 else 0 for state in targets]
    formula_matches = 0
    for state in targets:
        coefficients, _, _, _, last = state
        c1, w = coefficients[0], coefficients[2]
        r2 = exp407.FIELD.mul(c1, c1)
        expected = (
            exp407.FIELD.mul(last, exp407.FIELD.inv(w)),
            c1,
            r2,
            exp407.FIELD.mul(r2, c1) ^ w,
        )
        code, flags = exp407.exp406.pivot_code_from_state(state, exp407.FIELD)
        assert code == expected and tuple(flags) == (0, 0, 0)
        formula_matches += 1
    global_clean_indices = np.flatnonzero(np.all(registers == 0, axis=0)).tolist()
    target_clean_indices = np.flatnonzero(np.all(registers[target_mask] == 0, axis=0)).tolist()
    exp411 = json.loads(EXP411_RECEIPT.read_text(encoding="utf-8"))
    roundtrip = exp411["controlled_inverse_stream_roundtrip"]
    required_clean = int(roundtrip["smallest_successful_workspace"])
    failed = [int(item["workspace_wires"]) for item in roundtrip["failed_workspace_attempts"]]

    assert len(states) == 768 and len(targets) == 37
    assert all(value != 0 for value in target_c3)
    assert formula_matches == len(targets)
    assert required_clean == 27 and failed[-2:] == [25, 26]
    assert len(global_clean_indices) < required_clean + 1

    receipt = {
        "experiment": "exp-414-p1-bm-state-to-pivot-audit",
        "status": "AUDIT_BLOCKED_EXP411_CLEAN_WORKSPACE_FOR_OFF_BRANCH_IDENTITY",
        "scope": "Measure whether Exp-411's controlled streamed-inverse wrapper can run as one p=1 stage while preserving all other checked BM states.",
        "target_branch": {
            "signature": "L=3, shift=1",
            "checked_cases": len(targets),
            "formula": "w=C3; a=last/w; r=C1; t=r^2; u=r^3+w; flags=000",
            "C3_nonzero_cases": sum(value != 0 for value in target_c3),
            "C3_zero_cases": sum(value == 0 for value in target_c3),
            "formula_matches_exp406": formula_matches,
        },
        "wrapper_reference": {
            "source_experiment": "exp-411-controlled-hmr-feasibility",
            "minimum_measured_clean_workspace_wires": required_clean,
            "failed_workspace_sizes": failed,
            "measured_Q_in_isolated_12_bit_probe": int(roundtrip["measurement"]["Q"]),
            "measurement_phase_flips": int(roundtrip["measurement"]["phase_flips"]),
            "scratch_hmr_behavior": "ControlledBuilder.hmr performs HMR on its scratch register unconditionally after selector-controlled Fredkin transfers.",
        },
        "available_wires": {
            "register_qubits": 78,
            "wires_zero_on_all_768_checked_states": len(global_clean_indices),
            "globally_zero_wire_indices": global_clean_indices,
            "target_p1_wires_zero_on_all_37_target_states": len(target_clean_indices),
            "target_clean_wire_indices": target_clean_indices,
            "after_reserving_one_global_clean_selector_wire": len(global_clean_indices) - 1,
            "clean_workspace_shortfall_for_27_wire_wrapper": required_clean - (len(global_clean_indices) - 1),
        },
        "blocker": "The p=1 target subset has 44 zero wires, but those wires carry data on off-branch BM states and are unsafe as the wrapper's shared scratch. Exp-411's HMR runs unconditionally on its scratch register even when the selector is false, so target-only clean wires would be measured/reset off-branch and violate exact identity. Only 11 wires are zero across the full checked 768-state corpus; reserving one globally clean wire for a one-hot selector leaves 10, which is 17 short of the measured 27-wire workspace. A selector-aware HMR wrapper with dirty off-branch workspace or a reversible state-compaction stage is required before the p=1 inverse can fit this interface.",
        "limitation": "No p=1 circuit was emitted; therefore no Q, output-code, scratch-clean, off-branch-identity, or phase claim is made for a p=1 stage.",
        "coverage": {
            "GF4_exhaustive_embedded_prefixes": gf4_count,
            "GF2_12_prefixes": gf12_count,
            "checked_BM_states": len(states),
            "target_branch_count": len(targets),
            "off_branch_count": len(states) - len(targets),
        },
    }
    (OUT / "result.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
