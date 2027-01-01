"""Screen p2's pivot mapping and a one-wire controlled-HMR schedule."""
from __future__ import annotations

import hashlib
import importlib.util
import itertools
import json
import sys
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
KMB = OUT / "serial_hmr_roundtrip.kmb"
RECEIPT = OUT / "result.json"


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


exp417 = load(
    "exp417_p2_audit_for_exp424",
    ROOT / "experiments/exp-417-p2-wrapper-workspace-audit/p2_workspace_audit.py",
)
exp406 = load(
    "exp406_decoder_for_exp424",
    ROOT / "experiments/exp-406-pivot-code-decoder/pivot_code_decoder.py",
)
exp411 = load(
    "exp411_hmr_for_exp424",
    ROOT / "experiments/exp-411-controlled-hmr-feasibility/controlled_hmr_probe.py",
)
km = exp411.km


def pack_words(words) -> int:
    return sum(
        ((int(word) >> bit) & 1) << (word_index * 12 + bit)
        for word_index, word in enumerate(words)
        for bit in range(12)
    )


def affine_fit_contradictions(pairs) -> tuple[int, int]:
    """Fit outputs as affine functions of the 48 input bits over GF(2)."""
    basis: dict[int, tuple[int, int]] = {}
    contradictions = 0
    for code, prefix in pairs:
        input_bits = pack_words(code) | (1 << 48)
        output_bits = pack_words(prefix)
        while input_bits:
            pivot = input_bits.bit_length() - 1
            if pivot not in basis:
                basis[pivot] = (input_bits, output_bits)
                break
            old_input, old_output = basis[pivot]
            input_bits ^= old_input
            output_bits ^= old_output
        if input_bits == 0 and output_bits:
            contradictions += 1
    return len(basis), contradictions


def distinguishing_positions(value: int, universe: list[int]) -> list[int]:
    """Greedily find a compact bit signature unique in the observed union."""
    competitors = {other for other in universe if other != value}
    selected: list[int] = []
    while competitors:
        scores = [
            sum(((other >> bit) & 1) != ((value >> bit) & 1) for other in competitors)
            for bit in range(48)
        ]
        best = max(range(48), key=scores.__getitem__)
        if scores[best] == 0:
            raise AssertionError("observed source/target value is not unique")
        selected.append(best)
        competitors = {
            other for other in competitors
            if ((other >> best) & 1) == ((value >> best) & 1)
        }
    return selected


class SerialHMRControlledBuilder(exp411.ControlledBuilder):
    """Reuse one globally clean wire for vector HMR calls, one bit at a time."""

    def __init__(self, base, selector, work, hmr_wire):
        super().__init__(base, selector, work)
        self.hmr_wire = hmr_wire
        self.hmr_bit_calls = 0

    def hmr(self, target, output):
        sources = exp411.items(target)
        outputs = exp411.items(output)
        if len(sources) != len(outputs):
            raise AssertionError("HMR source/output width mismatch")
        for source, transcript_bit in zip(sources, outputs, strict=True):
            # A one-wire Fredkin transfer leaves the global scratch zero when
            # selector=0, so unconditional HMR cannot consume off-branch data.
            self.base.ccx(self.selector, source, self.hmr_wire)
            self.base.ccx(self.selector, self.hmr_wire, source)
            self.base.ccx(self.selector, source, self.hmr_wire)
            self.base.hmr(km.array([self.hmr_wire]), km.array([transcript_bit]))
            self.hmr_bit_calls += 1


def serial_hmr_roundtrip(workspace_count: int) -> dict:
    builder = km.CircuitBuilder()
    selector = builder.alloc_qubits(1)[0]
    data = builder.alloc_qubits(12)
    workspace = builder.alloc_qubits(workspace_count)
    if workspace_count < 2:
        raise ValueError("serial HMR needs a dedicated scratch wire and work wires")
    pool = exp411.ScratchPool(builder, workspace[:-1])
    controlled = SerialHMRControlledBuilder(builder, selector, pool, workspace[-1])
    transcript = exp411.lw.inverse_stream_forward(controlled, data)
    exp411.lw.ar.inverse_inplace_reverse(controlled, data, transcript)
    pool.assert_released()
    circuit = builder.finish_circuit()

    values = np.arange(1 << 12, dtype=np.uint16)
    selectors = np.repeat(np.asarray([False, True]), len(values))
    data_values = np.tile(values, 2)
    data_bits = ((data_values[None, :] >> np.arange(12, dtype=np.uint16)[:, None]) & 1).astype(bool)
    simulator = km.Simulator(
        batch_size=len(selectors), seed=4242026,
        debug_print=False, counting_operations=True,
    )
    simulator.use_same_registers_as(circuit)
    simulator.write_across_shots(km.array([selector]), selectors[None, :])
    simulator.write_across_shots(data, data_bits)
    simulator.do(circuit)
    actual_data = simulator.read_across_shots(data)
    actual_workspace = simulator.read_across_shots(workspace)
    phase = np.asarray(simulator.read_phase_flipped_across_shots(), dtype=bool)
    after = exp411.bits_to_int(actual_data)
    off_branch = ~selectors
    on_branch = selectors
    return {
        "workspace_wires_including_serial_hmr": workspace_count,
        "workspace_pool_wires": workspace_count - 1,
        "peak_pool_in_use": int(pool.peak),
        "serial_hmr_wire_peak": 1,
        "single_bit_hmr_calls": controlled.hmr_bit_calls,
        "basis_values_per_selector": len(values),
        "selector_cases": {"false": int(off_branch.sum()), "true": int(on_branch.sum())},
        "Q": int(circuit.num_qubits),
        "static_paid_toffolis": int(circuit.operation_statistics().num_toffoli_like),
        "dynamic_paid_toffolis": int(simulator.operation_statistics().num_toffoli_like),
        "data_restored_off_branch": bool(np.array_equal(after[off_branch], data_values[off_branch])),
        "data_restored_on_branch": bool(np.array_equal(after[on_branch], data_values[on_branch])),
        "workspace_clean_all_shots": not bool(np.any(actual_workspace)),
        "phase_flips": int(np.count_nonzero(phase)),
    }, circuit


def p2_mapping_analysis() -> dict:
    prefixes, gf4_count, gf12_count = exp417.exp407.checked_prefixes()
    states = [exp417.BM.bm_prefix_states(prefix, exp417.FIELD)[-1].key() for prefix in prefixes]
    pairs = []
    for prefix, state in zip(prefixes, states, strict=True):
        if (state[2], state[3]) != (2, 2):
            continue
        _, (code, flags) = exp417.p2_formula(state)
        assert tuple(flags) == (0, 0, 0)
        pairs.append((tuple(code), tuple(prefix)))
    codes = [code for code, _ in pairs]
    targets = [target for _, target in pairs]
    decoded = exp406.pivot.decode_values(
        np.asarray(codes, dtype=np.uint16),
        np.zeros((len(codes), 3), dtype=np.uint8),
        exp417.FIELD,
    )
    if not np.array_equal(decoded, np.asarray(targets, dtype=np.uint16)):
        raise AssertionError("classical pivot decoder did not reproduce p2 prefixes")

    source_bits = [pack_words(value) for value in codes]
    target_bits = [pack_words(value) for value in targets]
    universe = list(dict.fromkeys(source_bits + target_bits))
    nonidentity = [(src, dst) for src, dst in zip(source_bits, target_bits, strict=True) if src != dst]
    source_signatures = [distinguishing_positions(src, universe) for src, _ in nonidentity]
    output_signatures = [distinguishing_positions(dst, universe) for _, dst in nonidentity]
    affine_rank, affine_contradictions = affine_fit_contradictions(pairs)
    return {
        "prefixes_total": len(prefixes),
        "GF4_exhaustive_embedded_prefixes": gf4_count,
        "GF2_12_prefixes": gf12_count,
        "p2_target_rows": len(pairs),
        "off_branch_rows": len(prefixes) - len(pairs),
        "distinct_p2_codes": len(set(codes)),
        "distinct_target_prefixes": len(set(targets)),
        "classical_exp406_decoder_matches_all_targets": True,
        "identity_mappings": len(pairs) - len(nonidentity),
        "nonidentity_mappings": len(nonidentity),
        "source_target_value_union_size": len(universe),
        "greedy_source_signature_controls": {
            "min": min(map(len, source_signatures)),
            "median": float(np.median([len(v) for v in source_signatures])),
            "max": max(map(len, source_signatures)),
            "total": sum(map(len, source_signatures)),
        },
        "greedy_output_signature_controls": {
            "min": min(map(len, output_signatures)),
            "median": float(np.median([len(v) for v in output_signatures])),
            "max": max(map(len, output_signatures)),
            "total": sum(map(len, output_signatures)),
        },
        "affine_fit": {
            "input_rank_with_constant": affine_rank,
            "contradictory_rows": affine_contradictions,
        },
        "p2_formula": "q=C2+(C1+B1)*B1; a=last/q; r=B1; t=q+r^2; u=(C1+B1)*q+r^3",
    }


def main() -> None:
    mapping = p2_mapping_analysis()
    hmr, circuit = serial_hmr_roundtrip(workspace_count=27)
    wrapper_pass = all((
        hmr["data_restored_off_branch"],
        hmr["data_restored_on_branch"],
        hmr["workspace_clean_all_shots"],
        hmr["phase_flips"] == 0,
    ))
    circuit.to_file(str(KMB), format="kmb")
    with KMB.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    result = {
        "experiment": "exp-424-p2-serial-hmr-probe",
        "status": "P2_MAPPING_ANALYSIS_AND_SERIAL_HMR_PROBE_PASS_STAGE_NOT_BUILT" if wrapper_pass else "SERIAL_HMR_WRAPPER_MISMATCH",
        "scope": "Classically verify the 648 p2 pivot-code mappings, then test whether one-wire-at-a-time selector-aware HMR preserves both branches while fitting a 27-wire workspace. This does not build the BM-state-to-pivot stage or full p2 decoder tail.",
        "p2_mapping": mapping,
        "serial_hmr_workspace_probe": hmr,
        "verification": {
            "all_p2_code_to_prefix_mappings_match_classical_decoder": mapping["classical_exp406_decoder_matches_all_targets"],
            "serial_wrapper_off_branch_identity": hmr["data_restored_off_branch"],
            "serial_wrapper_on_branch_roundtrip": hmr["data_restored_on_branch"],
            "serial_wrapper_workspace_clean": hmr["workspace_clean_all_shots"],
            "serial_wrapper_zero_phase_flips": hmr["phase_flips"] == 0,
        },
        "resources": {"probe_kmb": KMB.name, "probe_kmb_sha256": digest},
        "remaining_blocker": "The p2 branch still needs a reversible BM-state-to-pivot-code stage. The closed-form map requires a variable-denominator division by q; this probe does not compose that arithmetic with the p2 selector or claim all-768 BM-state behavior.",
        "limitations": [
            "The 648 target-code-to-prefix checks are classical model checks, not a p2 quantum circuit.",
            "The serial-HMR circuit checks all 4,096 12-bit basis values with selector false and true, not coherent superpositions.",
            "No end-to-end p2 BM-state stage or p2 selective decoder tail is claimed.",
        ],
    }
    RECEIPT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
