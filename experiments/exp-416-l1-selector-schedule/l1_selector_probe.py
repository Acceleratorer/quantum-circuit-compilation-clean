"""Build Exp-405's L1 S2 update under a reversible shared-base selector."""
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


exp403 = load("exp403_l0_for_exp416", ROOT / "experiments/exp-403-bm-streaming-third-step/third_step_l0.py")
exp405 = load("exp405_subspaces_for_exp416", ROOT / "experiments/exp-405-bm-streaming-third-branches/third_step_subspaces.py")
exp409 = load("exp409_audit_for_exp416", ROOT / "experiments/exp-409-bm-s2-composition-audit/compose_audit.py")
exp399 = exp405.exp399
km = exp405.km
lw = exp399.exp398.lw
ar = exp399.ar
FIELD = exp405.FIELD

exp413 = load("exp413_shared_base_for_exp416", ROOT / "experiments/exp-413-controlled-s2-shared-base/controlled_s2_probe.py")
ScopedPool = exp413.ScopedPool
HMRScopedControlledBuilder = exp413.HMRScopedControlledBuilder
items = exp413.items


class ReservablePool(ScopedPool):
    phase = "before controlled stage"
    last_hmr_request = None

    def alloc_hmr(self, count):
        self.last_hmr_request = count
        return super().alloc_hmr(count)

    def reserve(self, value):
        flat = items(value)
        if any(item in self.in_use for item in flat):
            raise AssertionError("cannot reserve a borrowed scratch wire")
        self.in_use.extend(flat)
        self.peak = max(self.peak, len(self.in_use))

    def release_reservation(self, value):
        self.free(value)

    def alloc_qubits_excluding(self, count, exclude):
        excluded = list(exclude)
        candidates = [wire for wire in self.work_wires if wire not in self.in_use and wire not in excluded]
        if count > len(candidates):
            raise AssertionError(
                f"need {count} clean controlled-gate ancillas; only {len(candidates)} remain"
            )
        result = km.array(candidates[:count])
        self.in_use.extend(list(result))
        self.peak = max(self.peak, len(self.in_use))
        return result


class AliasSafeControlledBuilder(HMRScopedControlledBuilder):
    """Keep controlled-gate ancillas distinct from every gate operand."""

    def ccx(self, control1, control2, target):
        for left, middle, right in zip(items(control1), items(control2), items(target)):
            if isinstance(left, km.q) and isinstance(middle, km.q) and isinstance(right, km.q):
                ancilla = self.work.alloc_qubits_excluding(
                    1, [self.selector, left, middle, right]
                )[0]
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

    def ccz(self, control1, control2, control3):
        for left, middle, right in zip(items(control1), items(control2), items(control3)):
            if isinstance(left, km.q) and isinstance(middle, km.q) and isinstance(right, km.b):
                self._phase_ccz_if(left, middle, right)
            elif isinstance(left, km.q) and isinstance(middle, km.q) and isinstance(right, km.q):
                ancilla = self.work.alloc_qubits_excluding(
                    1, [self.selector, left, middle, right]
                )[0]
                self.base.ccx(left, middle, ancilla)
                self.base.ccz(self.selector, ancilla, right)
                self.base.ccx(left, middle, ancilla)
                self.work.free(ancilla)
            else:
                raise TypeError("controlled CCZ probe encountered an unsupported control type")


class BuildBlocked(RuntimeError):
    def __init__(self, stage: str, error: Exception, pool: ReservablePool):
        super().__init__(f"{type(error).__name__}: {error}")
        self.stage = stage
        self.resources = {
            "borrowed_peak_before_failure": pool.peak,
            "borrowed_live_at_failure": len(pool.in_use),
            "unconditional_hmr_clean_wires": len(pool.hmr_wires),
            "HMR_scratch_peak": pool.peak_hmr,
            "HMR_allocations_completed": pool.hmr_allocations,
            "HMR_scratch_request_at_failure": pool.last_hmr_request,
            "circuit_phase_at_failure": pool.phase,
        }


def words_to_bits(words: np.ndarray) -> np.ndarray:
    return ((words[:, :, None] >> np.arange(12, dtype=np.uint16)) & 1).transpose(1, 2, 0).reshape(48, len(words)).astype(bool)


def bits_to_words(bits: np.ndarray) -> np.ndarray:
    grouped = bits.reshape(4, 12, bits.shape[1]).astype(np.uint16)
    return ((grouped * (np.uint16(1) << np.arange(12, dtype=np.uint16)[None, :, None])).sum(axis=1)).T


def controlled_divide(builder, numerator, denominator):
    builder.work.phase = "controlled L1 divide"
    transcript = lw.inverse_stream_forward(builder, denominator)
    product = builder.alloc_qubits(12)
    ar.mul_xor(builder, numerator, denominator, product)
    builder.swap(numerator, product)
    input_mask = builder.alloc_bits(12)
    builder.hmr(product, input_mask)
    builder.free(product)
    ar.inverse_inplace_reverse(builder, denominator, transcript)
    ar.phase_product(builder, numerator, denominator, input_mask)
    builder.free(input_mask)


def controlled_multiply_in_place(builder, value, factor):
    builder.work.phase = "controlled L1 safe multiply"
    product = builder.alloc_qubits(12)
    ar.mul_xor(builder, value, factor, product)
    builder.swap(value, product)
    transcript = lw.inverse_stream_forward(builder, factor)
    ar.mul_xor(builder, value, factor, product)
    builder.free(product)
    ar.inverse_inplace_reverse(builder, factor, transcript)


def xor_word(builder, source, target):
    for left, right in zip(source, target):
        builder.cx(left, right)


def controlled_word_xor(builder, control, source, target):
    for left, right in zip(source, target):
        builder.ccx(control, left, right)


def l1_stage(builder, prefix, added, pool):
    backup1 = added[:12]
    last = added[12:24]
    linear = added[24:27]
    shift = added[27:30]

    # L=1: C1=last!=0 and C2=0. Keep shift[1] unchanged through all HMRs.
    pool.reserve(backup1)
    try:
        ar.linear_xor(builder, prefix[0], backup1, ar.square_columns(12))
        ar.mul_xor(builder, backup1, last, prefix[2])
        ar.linear_xor(builder, prefix[0], backup1, ar.square_columns(12))
    finally:
        pool.release_reservation(backup1)
    controlled_divide(builder, prefix[2], last)

    # Use shift[2] as the safe-factor flag. It is clean on the selected L1
    # branch and controlled gates leave it unchanged on every off branch.
    pool.reserve(shift[2])
    pool.reserve(backup1[:10])
    try:
        exp399.exp398.zero_xor(builder, prefix[2], shift[2], backup1[:10])
    finally:
        pool.release_reservation(backup1[:10])
    builder.cx(shift[2], prefix[2][0])
    controlled_multiply_in_place(builder, last, prefix[2])

    builder.cx(shift[2], prefix[2][0])
    # No more HMR/transcript work follows. Copy the original branch bit now so
    # shift[1] can be updated as output while later controlled cleanup runs.
    selector_copy = linear[2]
    builder.base.cx(shift[1], selector_copy)
    pool.reserve(selector_copy)
    post = AliasSafeControlledBuilder(builder.base, selector_copy, pool)
    pool.phase = "controlled L1 output-state update after HMR cleanup"
    builder.x(shift[2])  # n=[ratio != 0]
    post.cx(shift[2], linear[0])
    post.cx(shift[2], linear[1])
    post.x(shift[0])
    post.cx(shift[2], shift[1])
    post.x(shift[2])
    pool.reserve(backup1[:10])
    try:
        exp399.exp398.zero_xor(post, prefix[2], shift[2], backup1[:10])
    finally:
        pool.release_reservation(backup1[:10])
    pool.release_reservation(shift[2])
    pool.reserve(backup1)
    try:
        controlled_word_xor(post, linear[1], prefix[0], backup1)
    finally:
        pool.release_reservation(backup1)
    xor_word(post, prefix[2], prefix[1])
    xor_word(post, prefix[1], prefix[2])
    return {
        "selector_copy_wire": str(selector_copy),
        "selector_source_wire": str(shift[1]),
        "selector_uncompute_note": "For the 768-case set, final prefix[0][0] is one on every old-L1 output and zero on every old-L0/L2 output.",
    }


def expected_all_l0_l1(values):
    baseline_prefix, baseline_added, old_l, _ = exp409.expected_state(values, None)
    expected_prefix = baseline_prefix.copy()
    expected_added = baseline_added.copy()
    for target_l in (0, 1):
        prefix, added, _, selected = exp409.expected_state(values, target_l)
        expected_prefix[selected] = prefix[selected]
        expected_added[:, selected] = added[:, selected]
    return expected_prefix, expected_added, old_l


def build_attempt(max_qubits: int):
    base_path = OUT / "base_for_build.kmb"
    exp399.KMB = base_path
    base, _, _, _ = exp399.build()
    base_path.unlink(missing_ok=True)
    l0_stage = exp403.build_branch_stage()[0]

    builder = km.CircuitBuilder()
    prefix = [builder.alloc_qubits(12) for _ in range(4)]
    added = builder.alloc_qubits(30)
    builder.set_max_qubits(max_qubits)
    linear = added[24:27]
    shift = added[27:30]

    test_zero_bits = list(prefix[0][9:12]) + list(prefix[1][9:12])
    work_wires = list(prefix[1]) + [shift[2], linear[1], shift[0]] + list(added[:12]) + list(prefix[0][9:12])
    hmr_wires = list(added[:12]) + test_zero_bits + [linear[2]]
    pool = ReservablePool(builder, work_wires, hmr_wires)
    controlled = AliasSafeControlledBuilder(builder, shift[1], pool)
    try:
        stage = l1_stage(controlled, prefix, added, pool)
    except Exception as exc:
        raise BuildBlocked("controlled L1 arithmetic/HMR", exc, pool) from exc

    # Clear the selector copy from one bit in this 768-case final BM signature.
    selector = linear[2]
    builder.cx(prefix[0][0], selector)
    pool.release_reservation(selector)
    pool.assert_released()
    return base + l0_stage + builder.finish_circuit(), prefix, added, pool, stage


def main() -> None:
    try:
        circuit, prefix, added, pool, stage = build_attempt(78)
    except Exception as exc:
        blocked_stage = exc.stage if isinstance(exc, BuildBlocked) else "before staged resource capture"
        result = {
            "experiment": "exp-416-l1-selector-schedule",
            "status": "BLOCKED_L1_SELECTOR_BUILD",
            "scope": "Attempted Exp-405 L1 arithmetic update under a retained selector copy on the shared Exp-399 + Exp-403 base.",
            "Q_limit": 78,
            "failure": f"{type(exc).__name__}: {exc}",
            "failure_stage": blocked_stage,
            "selector_plan": "Compute linear[2]=shift[1] AND NOT shift[2] before the suffix; defer the shift[1] update until after all controlled HMR/transcript work; clear the selector from final prefix[0][0].",
            "resource_evidence": exc.resources if isinstance(exc, BuildBlocked) else {},
            "limitation": "No selector-controlled L1 suffix or full L0/L1/L2 map is claimed. This is a failure for this wrapper and selector schedule, not a lower bound on all Q78 constructions.",
        }
        (OUT / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2))
        return

    values = exp409.inputs_768()
    simulator = km.Simulator(batch_size=len(values), seed=4162026,
                             debug_print=False, counting_operations=True)
    simulator.use_same_registers_as(circuit)
    prefix_wires = km.array([q for word in prefix for q in word])
    simulator.write_across_shots(prefix_wires, words_to_bits(values))
    simulator.do(circuit)
    actual_prefix = bits_to_words(simulator.read_across_shots(prefix_wires))
    actual_added = simulator.read_across_shots(added)
    phase = np.asarray(simulator.read_phase_flipped_across_shots(), dtype=bool)
    expected_prefix, expected_added, old_l = expected_all_l0_l1(values)
    off_l1 = old_l != 1
    mismatch_rows = np.flatnonzero(
        np.any(actual_prefix != expected_prefix, axis=1)
        | np.any(actual_added != expected_added, axis=0)
    )
    l1_mismatch_rows = mismatch_rows[old_l[mismatch_rows] == 1]

    def added_words(bits, row):
        return [
            sum(int(bits[offset + bit, row]) << bit for bit in range(12))
            for offset in (0, 12)
        ]

    def state_code(bits, row, offset):
        return sum(int(bits[offset + bit, row]) << bit for bit in range(3))

    first_mismatch = None
    if len(l1_mismatch_rows):
        row = int(l1_mismatch_rows[0])
        first_mismatch = {
            "row": row,
            "input": [int(value) for value in values[row]],
            "actual_prefix": [int(value) for value in actual_prefix[row]],
            "expected_prefix": [int(value) for value in expected_prefix[row]],
            "actual_B1_last": added_words(actual_added, row),
            "expected_B1_last": added_words(expected_added, row),
            "actual_L_shift": [state_code(actual_added, row, 24), state_code(actual_added, row, 27)],
            "expected_L_shift": [state_code(expected_added, row, 24), state_code(expected_added, row, 27)],
        }
    all_states_match = bool(np.array_equal(actual_prefix, expected_prefix) and np.array_equal(actual_added, expected_added))
    l1_states_match = bool(np.array_equal(actual_prefix[old_l == 1], expected_prefix[old_l == 1]) and np.array_equal(actual_added[:, old_l == 1], expected_added[:, old_l == 1]))
    off_branch_matches = bool(np.array_equal(actual_prefix[off_l1], expected_prefix[off_l1]) and np.array_equal(actual_added[:, off_l1], expected_added[:, off_l1]))
    phase_is_clear = not bool(np.any(phase))
    s3_is_preserved = bool(np.array_equal(actual_prefix[:, 3], values[:, 3]))
    scratch_is_released = not bool(pool.in_use)
    temporary_high_l_is_clean = not bool(np.any(actual_added[26]))
    within_qubit_limit = int(circuit.num_qubits) <= 78
    passed = all((all_states_match, off_branch_matches, phase_is_clear, s3_is_preserved,
                  scratch_is_released, temporary_high_l_is_clean, within_qubit_limit))
    failure_reasons = [
        label for label, ok in (
            ("state_mismatch", all_states_match),
            ("off_branch_mismatch", off_branch_matches),
            ("phase_flip", phase_is_clear),
            ("S3_changed", s3_is_preserved),
            ("borrowed_scratch_live", scratch_is_released),
            ("temporary_high_L_bit_dirty", temporary_high_l_is_clean),
            ("Q_limit_exceeded", within_qubit_limit),
        ) if not ok
    ]
    result = {
        "experiment": "exp-416-l1-selector-schedule",
        "status": "PASS_L1_S2_UPDATE_ON_SHARED_BASE" if passed else "MISMATCH_L1_SELECTOR_SCHEDULE",
        "failure_reasons": failure_reasons,
        "scope": "Shared Exp-399 base plus Exp-403 L0 map plus selector-controlled Exp-405 L1 S2 update; old-L2 remains identity and is checked as an off branch.",
        "coverage": {"prefixes": int(len(values)), "old_L0": int(np.count_nonzero(old_l == 0)), "old_L1": int(np.count_nonzero(old_l == 1)), "old_L2": int(np.count_nonzero(old_l == 2))},
        "resources": {"peak_qubits": int(circuit.num_qubits), "static_paid_toffolis": int(circuit.operation_statistics().num_toffoli_like), "peak_borrowed_wires": pool.peak, "peak_hmr_scratch_wires": pool.peak_hmr},
        "selector_plan": stage,
        "verification": {
            "matches_target_model_all_768": all_states_match,
            "L1_target_cases_match": l1_states_match,
            "L1_target_mismatch_count": int(len(l1_mismatch_rows)),
            "first_L1_target_mismatch": first_mismatch,
            "off_branch_identity_matches": off_branch_matches,
            "off_branch_mismatches": int(np.count_nonzero(np.any(actual_prefix[off_l1] != expected_prefix[off_l1], axis=1) | np.any(actual_added[:, off_l1] != expected_added[:, off_l1], axis=0))),
            "off_branch_phase_flips": int(np.count_nonzero(phase[off_l1])),
            "L1_target_phase_flips": int(np.count_nonzero(phase[old_l == 1])),
            "total_phase_flips": int(np.count_nonzero(phase)),
            "no_phase_flips": phase_is_clear,
            "S3_preserved": s3_is_preserved,
            "borrowed_scratch_released": scratch_is_released,
            "temporary_high_L_bit_clean": temporary_high_l_is_clean,
        },
    }
    (OUT / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
