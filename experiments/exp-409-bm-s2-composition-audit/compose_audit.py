"""Audit whether Exp-403/405 S2 suffixes compose into one Q78 map."""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np


sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


exp403 = load("exp403_l0_for_exp409", ROOT / "experiments/exp-403-bm-streaming-third-step/third_step_l0.py")
exp405 = load("exp405_subspaces_for_exp409", ROOT / "experiments/exp-405-bm-streaming-third-branches/third_step_subspaces.py")
exp399 = exp405.exp399
km = exp405.km
bm = exp405.bm
FIELD = exp405.FIELD
PREFIX_WORDS = 4
ADDED_QUBITS = 30


def inputs_768() -> np.ndarray:
    rows: list[tuple[int, int, int, int]] = []
    for index in range(256):
        s2 = index * 17 & 0xFFF
        s3 = index * 73 + 19 & 0xFFF
        rows.append((0, 0, s2, s3))
    for index in range(256):
        s0 = index + 1
        first_ratio = index & 3
        c1 = s0 ^ first_ratio
        s1 = FIELD.mul(first_ratio, s0) ^ FIELD.mul(s0, s0)
        ratio = index * 17 & 0xFFF
        s2 = FIELD.mul(ratio, s0) ^ FIELD.mul(FIELD.mul(c1, c1), s0)
        s3 = index * 109 + 37 & 0xFFF
        rows.append((s0, s1, s2, s3))
    for index in range(256):
        last = index + 1
        ratio = index * 17 & 0xFFF
        s2 = FIELD.mul(ratio, last)
        s3 = index * 131 + 53 & 0xFFF
        rows.append((0, last, s2, s3))
    return np.asarray(rows, dtype=np.uint16)


def expected_state(values: np.ndarray, selected_l: int | None, *, apply_all: bool = False):
    prefix = np.empty_like(values)
    added = np.zeros((ADDED_QUBITS, len(values)), dtype=bool)
    old_l = np.empty(len(values), dtype=np.uint8)
    selected = np.zeros(len(values), dtype=bool)
    for row, symbols in enumerate(values):
        two = bm.bm_prefix_states((int(symbols[0]), int(symbols[1])), FIELD)[-1]
        old_l[row] = two.linear_complexity
        selected[row] = apply_all or (selected_l is not None and two.linear_complexity == selected_l)
        state = (
            bm.bm_prefix_states((int(symbols[0]), int(symbols[1]), int(symbols[2])), FIELD)[-1]
            if selected[row]
            else two
        )
        coefficients = state.c_coefficients
        prefix[row] = (
            coefficients[0] if len(coefficients) > 0 else 0,
            coefficients[1] if len(coefficients) > 1 else 0,
            (coefficients[2] if len(coefficients) > 2 else 0)
            if selected[row] else int(symbols[2]),
            int(symbols[3]),
        )
        backup = state.backup_coefficients
        added[:12, row] = exp405.field_bits(backup[0] if backup else 0)
        added[12:24, row] = exp405.field_bits(state.last_discrepancy)
        added[24:27, row] = [(state.linear_complexity >> bit) & 1 for bit in range(3)]
        added[27:30, row] = [(state.shift >> bit) & 1 for bit in range(3)]
    return prefix, added, old_l, selected


def simulate(circuit, base_prefix, base_added, values: np.ndarray) -> dict:
    simulator = km.Simulator(batch_size=len(values), seed=4092026,
                             debug_print=False, counting_operations=True)
    simulator.use_same_registers_as(circuit)
    prefix_wires = km.array([q for word in base_prefix for q in word])
    added_wires = km.array(list(base_added))
    simulator.write_across_shots(prefix_wires, exp405.words_to_bits(values))
    simulator.do(circuit)
    phase_vector = simulator.read_phase_flipped_across_shots()
    return {
        "prefix": exp405.bits_to_words(simulator.read_across_shots(prefix_wires)),
        "added": simulator.read_across_shots(added_wires),
        "phase_vector": np.asarray(phase_vector, dtype=bool),
        "phase_flips": int(np.count_nonzero(phase_vector)),
    }


def scoped_check(name: str, circuit, prefix, added, values: np.ndarray, target_l: int) -> dict:
    actual = simulate(circuit, prefix, added, values)
    expected_prefix, expected_added, old_l, selected = expected_state(values, target_l)
    baseline_prefix, baseline_added, _, _ = expected_state(values, None)
    target_matches = np.all(actual["prefix"][selected] == expected_prefix[selected]) and np.all(
        actual["added"][:, selected] == expected_added[:, selected]
    )
    off_branch = ~selected
    off_matches = np.all(actual["prefix"][off_branch] == baseline_prefix[off_branch]) and np.all(
        actual["added"][:, off_branch] == baseline_added[:, off_branch]
    )
    return {
        "target_old_L": target_l,
        "resource_scope": "Exp-399 base plus this one suffix",
        "target_cases": int(selected.sum()),
        "off_branch_cases": int(off_branch.sum()),
        "target_model_matches": bool(target_matches),
        "off_branch_identity_matches": bool(off_matches),
        "off_branch_mismatches": int(np.count_nonzero(
            np.any(actual["prefix"][off_branch] != baseline_prefix[off_branch], axis=1)
            | np.any(actual["added"][:, off_branch] != baseline_added[:, off_branch], axis=0)
        )),
        "S3_preserved": bool(np.array_equal(actual["prefix"][:, 3], values[:, 3])),
        "phase_flips": actual["phase_flips"],
        "target_phase_flips": int(np.count_nonzero(actual["phase_vector"][selected])),
        "off_branch_phase_flips": int(np.count_nonzero(actual["phase_vector"][off_branch])),
        "peak_qubits": int(circuit.num_qubits),
        "static_paid_toffolis": int(circuit.operation_statistics().num_toffoli_like),
    }


def multiply_workspace_probe(workspace_size: int, dedicated_selector: bool = False) -> dict:
    builder = km.CircuitBuilder()
    prefix = [builder.alloc_qubits(12) for _ in range(PREFIX_WORDS)]
    added = builder.alloc_qubits(ADDED_QUBITS)
    if dedicated_selector:
        selector = builder.alloc_qubits(1)[0]
        builder.x(selector)
        builder.x(selector)
    workspace = list(added[:12]) + list(prefix[1]) + [added[29]]
    try:
        peak = exp405.multiply_in_place(
            builder,
            added[12:24],
            prefix[2],
            km.array(workspace[:workspace_size]),
        )
        circuit = builder.finish_circuit()
        return {"workspace_wires": workspace_size, "dedicated_selector": dedicated_selector,
                "build_succeeded": True,
                "peak_qubits": int(circuit.num_qubits), "peak_borrowed_wires": peak}
    except AssertionError as error:
        return {"workspace_wires": workspace_size, "dedicated_selector": dedicated_selector,
                "build_succeeded": False,
                "error": str(error)}


def main() -> None:
    values = inputs_768()
    assert len(values) == 768
    assert len({tuple(int(value) for value in row) for row in values}) == 768
    base_kmb = OUT / "exp399_base.kmb"
    exp399.KMB = base_kmb
    base, prefix, added, _ = exp399.build()
    base_kmb.unlink(missing_ok=True)
    stage0 = exp403.build_branch_stage()[0]
    stage1 = exp405.build_l1_stage()[0]
    stage2 = exp405.build_l2_stage()[0]
    stages = {"L0": stage0, "L1": stage1, "L2": stage2}

    stage_checks = {
        name: scoped_check(name, base + stage, prefix, added, values, int(name[1]))
        for name, stage in stages.items()
    }
    naive = base + stage0 + stage1 + stage2
    naive.to_file(str(OUT / "naive_unconditional_composition.kmb"), format="kmb")
    combined_actual = simulate(naive, prefix, added, values)
    full_prefix, full_added, _, _ = expected_state(values, None, apply_all=True)
    mismatch_rows = np.any(combined_actual["prefix"] != full_prefix, axis=1) | np.any(
        combined_actual["added"] != full_added, axis=0
    )

    width_probe_24 = multiply_workspace_probe(24)
    width_probe_25 = multiply_workspace_probe(25)
    width_probe_selector = multiply_workspace_probe(25, dedicated_selector=True)
    lowwidth_source = inspect_lowwidth_source()
    result = {
        "experiment": "exp-409-bm-s2-composition-audit",
        "status": "BLOCKED_NO_SELECTOR_CONTROLLED_COMPOSITION",
        "domain": {
            "deterministic_prefixes": 768,
            "distinct_prefixes": 768,
            "old_L0": 256,
            "old_L1": 256,
            "old_L2": 256,
            "old_L_distribution": {str(l): int(np.count_nonzero(
                [bm.bm_prefix_states((int(s[0]), int(s[1])), FIELD)[-1].linear_complexity == l for s in values]
            )) for l in (0, 1, 2)},
        },
        "per_suffix_off_branch_checks": stage_checks,
        "naive_unconditional_composition": {
            "order": ["L0", "L1", "L2"],
            "peak_qubits": int(naive.num_qubits),
            "static_paid_toffolis": int(naive.operation_statistics().num_toffoli_like),
            "full_bm_state_matches": not bool(np.any(mismatch_rows)),
            "mismatched_prefixes": int(np.count_nonzero(mismatch_rows)),
            "first_mismatch": None if not np.any(mismatch_rows) else {
                "input": [int(x) for x in values[int(np.flatnonzero(mismatch_rows)[0])]],
                "actual_prefix": [int(x) for x in combined_actual["prefix"][int(np.flatnonzero(mismatch_rows)[0])]],
                "expected_prefix": [int(x) for x in full_prefix[int(np.flatnonzero(mismatch_rows)[0])]],
            },
            "S3_preserved": bool(np.array_equal(combined_actual["prefix"][:, 3], values[:, 3])),
            "phase_flips": combined_actual["phase_flips"],
        },
        "L1_safe_multiply_workspace_probe": {
            "24_clean_wires": width_probe_24,
            "25_clean_wires": width_probe_25,
            "25_wire_pool_plus_dedicated_selector": width_probe_selector,
            "scope_note": "The Q79 figure is for a dedicated persistent selector in addition to the existing 25-wire L1 scratch pool. Reusing an existing control bit may avoid that width; it is not ruled out here.",
        },
        "controlled_cleanup_obstruction": lowwidth_source,
        "assessment": (
            "The L0 suffix is identity off its branch, but the Exp-405 L1/L2 suffixes are not. "
            "Appending them unconditionally therefore fails the all-branch state map even though "
            "the naive circuit stays within the measured width. A controlled implementation must "
            "gate their reversible operations and their measurement-based cleanup."
        ),
        "limitation": (
            "This is a blocked composition audit, not a selector-controlled S2 map. "
            "No impossibility result is claimed."
        ),
    }
    (OUT / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


def inspect_lowwidth_source() -> dict:
    import inspect

    source = inspect.getsource(exp399.exp398.lw.inverse_stream_forward)
    return {
        "inverse_stream_forward_hmr_on_input_register": "b.hmr(x[k:],raw[k:])" in source
        and "b.hmr(x[:k],raw[:k])" in source,
        "controlled_hmr_builder_method_available": hasattr(km.CircuitBuilder, "controlled_hmr"),
        "off_branch_risk": "The current L1/L2 divide invokes inverse_stream_forward on last; an unconditional HMR would measure a data word when its branch selector is false.",
    }


if __name__ == "__main__":
    main()
