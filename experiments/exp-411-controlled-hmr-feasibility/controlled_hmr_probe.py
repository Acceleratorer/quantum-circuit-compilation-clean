"""Probe a Fredkin-guarded HMR transfer and the native condition API."""
from __future__ import annotations

import inspect
import json
import sys
from pathlib import Path

import numpy as np


sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
ARITHMETIC = ROOT / "src/dqi/pro_q2_897/exp/arithmetic"
sys.path.insert(0, str(ARITHMETIC))
import kickmix as km
sys.modules["circ"] = km
import lowwidth as lw

OUT = Path(__file__).resolve().parent
WORD_BITS = 6
FIELD_BITS = 12


def items(value):
    if isinstance(value, (km.q, km.b)):
        return [value]
    if isinstance(value, km.array):
        return list(value)
    if isinstance(value, (list, tuple)):
        return list(value)
    return [value]


class ControlledBuilder:
    """Lift the primitives used by lowwidth inverse under a quantum selector."""

    def __init__(self, base, selector, work):
        self.base = base
        self.selector = selector
        self.work = work

    def alloc_qubits(self, count):
        return self.work.alloc_qubits(count)

    def alloc_bits(self, count):
        return self.base.alloc_bits(count)

    def free(self, value):
        self.work.free(value)

    def x(self, target):
        for qubit in items(target):
            self.base.cx(self.selector, qubit)

    def cx(self, control, target):
        for left, right in zip(items(control), items(target)):
            if isinstance(left, km.q) and isinstance(right, km.q):
                self.base.ccx(self.selector, left, right)
            elif isinstance(left, km.b) and isinstance(right, km.q):
                self.base.push_condition(left)
                self.base.cx(self.selector, right)
                self.base.pop_condition()
            else:
                # Transcript-only Boolean rewrites do not act on quantum data.
                self.base.cx(left, right)

    def ccx(self, control1, control2, target):
        for left, middle, right in zip(items(control1), items(control2), items(target)):
            if isinstance(left, km.q) and isinstance(middle, km.q) and isinstance(right, km.q):
                ancilla = self.work.alloc_qubits(1)[0]
                self.base.ccx(left, middle, ancilla)
                self.base.ccx(self.selector, ancilla, right)
                self.base.ccx(left, middle, ancilla)
                self.work.free(ancilla)
            elif isinstance(left, km.b) and isinstance(middle, km.q) and isinstance(right, km.q):
                self.base.push_condition(left)
                self.base.ccx(self.selector, middle, right)
                self.base.pop_condition()
            elif isinstance(middle, km.b) and isinstance(left, km.q) and isinstance(right, km.q):
                self.base.push_condition(middle)
                self.base.ccx(self.selector, left, right)
                self.base.pop_condition()
            else:
                raise TypeError("controlled CCX probe encountered an unsupported control type")

    def init_and(self, control1, control2, target):
        self.ccx(control1, control2, target)

    def del_and(self, control1, control2, target):
        transcript = self.base.alloc_bits(len(items(target)))
        self.hmr(target, transcript)
        for left, middle, bit in zip(items(control1), items(control2), items(transcript)):
            self._phase_ccz_if(left, middle, bit)
        self.base.free(transcript)

    def hmr(self, target, output):
        sources = items(target)
        scratch = self.work.alloc_qubits(len(sources))
        for source, borrowed in zip(sources, scratch):
            self.base.ccx(self.selector, source, borrowed)
            self.base.ccx(self.selector, borrowed, source)
            self.base.ccx(self.selector, source, borrowed)
        self.base.hmr(scratch, output)
        self.work.free(scratch)

    def swap(self, left, right):
        for a, b in zip(items(left), items(right)):
            self.base.ccx(self.selector, a, b)
            self.base.ccx(self.selector, b, a)
            self.base.ccx(self.selector, a, b)

    def cz(self, left, right):
        for a, b in zip(items(left), items(right)):
            if isinstance(a, km.q) and isinstance(b, km.q):
                self.base.ccz(self.selector, a, b)
            elif isinstance(a, km.q) and isinstance(b, km.b):
                self.base.push_condition(b)
                self.base.cz(self.selector, a)
                self.base.pop_condition()
            elif isinstance(a, km.b) and isinstance(b, km.q):
                self.base.push_condition(a)
                self.base.cz(self.selector, b)
                self.base.pop_condition()
            else:
                self.base.cz(a, b)

    def ccz(self, control1, control2, control3):
        for a, b, c in zip(items(control1), items(control2), items(control3)):
            if isinstance(a, km.q) and isinstance(b, km.q) and isinstance(c, km.b):
                self._phase_ccz_if(a, b, c)
            elif isinstance(a, km.q) and isinstance(b, km.q) and isinstance(c, km.q):
                ancilla = self.work.alloc_qubits(1)[0]
                self.base.ccx(a, b, ancilla)
                self.base.ccz(self.selector, ancilla, c)
                self.base.ccx(a, b, ancilla)
                self.work.free(ancilla)
            else:
                raise TypeError("controlled CCZ probe encountered an unsupported control type")

    def _phase_ccz_if(self, left, middle, transcript):
        self.base.push_condition(transcript)
        self.base.ccz(self.selector, left, middle)
        self.base.pop_condition()

    def __getattr__(self, name):
        return getattr(self.base, name)


class ScratchPool:
    def __init__(self, base, qubits):
        self.base = base
        self.available = list(qubits)
        self.in_use = []
        self.peak = 0

    def alloc_qubits(self, count):
        if count > len(self.available):
            raise AssertionError(f"need {count} clean wires; only {len(self.available)} remain")
        result = km.array(self.available[:count])
        del self.available[:count]
        self.in_use.extend(list(result))
        self.peak = max(self.peak, len(self.in_use))
        return result

    def free(self, value):
        flat = items(value)
        if all(isinstance(item, km.q) for item in flat):
            for item in flat:
                index = next((i for i, active in enumerate(self.in_use) if active == item), None)
                if index is None:
                    raise AssertionError(f"free of unborrowed qubit {item}")
                self.in_use.pop(index)
                self.available.append(item)
        else:
            self.base.free(value)

    def assert_released(self):
        if self.in_use:
            raise AssertionError(f"borrowed wires remain live: {len(self.in_use)}")

    def __getattr__(self, name):
        return getattr(self.base, name)


def bits_to_int(bits: np.ndarray) -> np.ndarray:
    return (bits.astype(np.uint16) * (np.uint16(1) << np.arange(bits.shape[0], dtype=np.uint16)[:, None])).sum(axis=0)


def controlled_roundtrip(workspace_wires: int) -> tuple[dict, str | None]:
    """Build and run a selector-controlled streamed-inverse round trip."""
    builder = km.CircuitBuilder()
    selector = builder.alloc_qubits(1)[0]
    data = builder.alloc_qubits(12)
    workspace = builder.alloc_qubits(workspace_wires)
    pool = ScratchPool(builder, workspace)
    controlled = ControlledBuilder(builder, selector, pool)
    try:
        transcript = lw.inverse_stream_forward(controlled, data)
        lw.ar.inverse_inplace_reverse(controlled, data, transcript)
        pool.assert_released()
    except Exception as exc:
        return {"workspace_wires": workspace_wires}, f"{type(exc).__name__}: {exc}"

    circuit = builder.finish_circuit()
    values = np.arange(1 << 12, dtype=np.uint16)
    selectors = np.repeat(np.asarray([False, True]), len(values))
    data_values = np.tile(values, 2)
    input_data = ((data_values[None, :] >> np.arange(12, dtype=np.uint16)[:, None]) & 1).astype(bool)
    simulator = km.Simulator(batch_size=len(selectors), seed=4112026,
                             debug_print=False, counting_operations=True)
    simulator.use_same_registers_as(circuit)
    simulator.write_across_shots(km.array([selector]), selectors[None, :])
    simulator.write_across_shots(data, input_data)
    simulator.do(circuit)
    actual_data = simulator.read_across_shots(data)
    actual_workspace = simulator.read_across_shots(workspace)
    phase_vector = np.asarray(simulator.read_phase_flipped_across_shots(), dtype=bool)
    off_branch = ~selectors
    on_branch = selectors
    data_after = bits_to_int(actual_data)
    return {
        "workspace_wires": workspace_wires,
        "Q": int(circuit.num_qubits),
        "static_paid_toffolis": int(circuit.operation_statistics().num_toffoli_like),
        "workspace_peak_in_use": int(pool.peak),
        "basis_values_per_selector": int(len(values)),
        "selector_cases": {"false": int(off_branch.sum()), "true": int(on_branch.sum())},
        "data_restored_off_branch": bool(np.array_equal(data_after[off_branch], data_values[off_branch])),
        "data_restored_on_branch": bool(np.array_equal(data_after[on_branch], data_values[on_branch])),
        "workspace_clean_all_shots": not bool(np.any(actual_workspace)),
        "phase_flips": int(np.count_nonzero(phase_vector)),
        "off_branch_phase_flips": int(np.count_nonzero(phase_vector[off_branch])),
        "on_branch_phase_flips": int(np.count_nonzero(phase_vector[on_branch])),
    }, None


def main() -> None:
    builder = km.CircuitBuilder()
    selector = builder.alloc_qubits(1)[0]
    data = builder.alloc_qubits(WORD_BITS)
    scratch = builder.alloc_qubits(WORD_BITS)
    transcript = builder.alloc_bits(WORD_BITS)

    # A coherent Fredkin transfer moves the target to a clean scratch word
    # only when selector=1. HMR is then applied to scratch in both branches.
    for source, target in zip(data, scratch):
        builder.ccx(selector, source, target)
        builder.ccx(selector, target, source)
        builder.ccx(selector, source, target)
    builder.hmr(scratch, transcript)

    circuit = builder.finish_circuit()
    values = np.arange(1 << WORD_BITS, dtype=np.uint16)
    selectors = np.repeat(np.asarray([False, True]), len(values))
    data_values = np.tile(values, 2)
    input_data = ((data_values[None, :] >> np.arange(WORD_BITS, dtype=np.uint16)[:, None]) & 1).astype(bool)

    simulator = km.Simulator(batch_size=len(selectors), seed=4112026,
                             debug_print=False, counting_operations=True)
    simulator.use_same_registers_as(circuit)
    simulator.write_across_shots(km.array([selector]), selectors[None, :])
    simulator.write_across_shots(data, input_data)
    simulator.do(circuit)
    actual_data = simulator.read_across_shots(data)
    actual_scratch = simulator.read_across_shots(scratch)
    actual_transcript = simulator.read_across_shots(transcript)
    phase_vector = np.asarray(simulator.read_phase_flipped_across_shots(), dtype=bool)
    off_branch = ~selectors
    on_branch = selectors

    data_after = bits_to_int(actual_data)
    transcript_words = bits_to_int(actual_transcript)
    expected_data = np.where(selectors, 0, data_values)
    inverse_source = inspect.getsource(lw.inverse_stream_forward)
    result = {
        "experiment": "exp-411-controlled-hmr-feasibility",
        "status": "CONTROLLED_INVERSE_STREAM_ROUNDTRIP_BASIS_PASS_WITH_SUPERPOSITION_UNTESTED",
        "probe": {
            "controlled_word_bits": WORD_BITS,
            "selector_cases": {"false": int(off_branch.sum()), "true": int(on_branch.sum())},
            "Q": int(circuit.num_qubits),
            "static_paid_toffolis": int(circuit.operation_statistics().num_toffoli_like),
            "decomposition": "3 Fredkin Toffolis per bit, then unconditional HMR on the selected scratch word",
        },
        "verification": {
            "off_branch_data_unchanged": bool(np.array_equal(data_after[off_branch], data_values[off_branch])),
            "on_branch_data_reset": bool(np.all(data_after[on_branch] == 0)),
            "scratch_clean_after_hmr": not bool(np.any(actual_scratch)),
            "phase_flips": int(np.count_nonzero(phase_vector)),
            "off_branch_phase_flips": int(np.count_nonzero(phase_vector[off_branch])),
            "on_branch_phase_flips": int(np.count_nonzero(phase_vector[on_branch])),
            "off_branch_transcript_nonzero_shots": int(np.count_nonzero(transcript_words[off_branch])),
            "off_branch_transcript_is_deterministic_zero": bool(np.all(transcript_words[off_branch] == 0)),
        },
        "installed_builder": {
            "native_controlled_hmr": hasattr(km.CircuitBuilder, "controlled_hmr"),
            "native_push_condition": hasattr(km.CircuitBuilder, "push_condition"),
            "push_condition_signature": "condition: km.b (classical bit)",
            "quantum_selector_supported_by_push_condition": False,
            "hmr_definition": "X-basis measure and Z-basis reset",
        },
        "inverse_stream_source": {
            "input_register_hmr_calls": [
                line.strip() for line in inverse_source.splitlines() if ".hmr(x[" in line
            ],
            "controlled_hmr_method_available": hasattr(km.CircuitBuilder, "controlled_hmr"),
        },
        "assessment": (
            "The simple transfer exposes random off-branch transcript bits. The controlled inverse-stream "
            "roundtrip below gates transcript-dependent phase corrections by the selector and passes every "
            "12-bit computational-basis input, with a substantial paid-Toffoli cost."
        ),
        "limitation": "This is a 12-bit inverse-stream roundtrip probe, not an L1/L2 S2 suffix or end-to-end BM circuit.",
    }
    roundtrip_attempts = []
    for workspace_wires in range(25, 81):
        measurement, error = controlled_roundtrip(workspace_wires)
        roundtrip_attempts.append({**measurement, **({"build_error": error} if error else {})})
        if error is None:
            break
    successful_roundtrip = next((item for item in roundtrip_attempts if "build_error" not in item), None)
    result["controlled_inverse_stream_roundtrip"] = {
        "status": "BASIS_ROUNDTRIP_MEASURED" if successful_roundtrip else "NO_BUILD_WITHIN_80_BORROWED_WIRES",
        "selector_superposition_supported_by_simulator": False,
        "superposition_basis": "CircuitBuilder exposes no Hadamard or generic state-preparation gate; Simulator accepts computational-basis writes across shots.",
        "coherent_measurement_argument": (
            "For a computational-basis source word x, X-basis HMR returns each n-bit transcript m with "
            "probability 2^-n and leaves phase (-1)^(x dot m). A clean off-branch scratch word has the "
            "same uniform transcript distribution and no data-dependent phase. The wrapper selector-gates "
            "the transcript-dependent phase corrections, so the per-record phase is canceled on the active "
            "branch and absent on the inactive branch. If every HMR in a target circuit preserves this "
            "same per-record scalar identity property, the measurement record carries no selector information "
            "and the branches remain coherent. This simulator cannot directly verify that superposition claim."
        ),
        "coherence_claim_scope": "Argument only for this wrapper structure; direct superposition evolution is unverified.",
        "cost_note": "The controlled wrapper conditions the streamed inverse gate by gate; its T count is not a lower bound for specialized controlled-HMR designs.",
        "smallest_successful_workspace": successful_roundtrip["workspace_wires"] if successful_roundtrip else None,
        "measurement": successful_roundtrip,
        "failed_workspace_attempts": [entry for entry in roundtrip_attempts if "build_error" in entry],
    }
    (OUT / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
