"""Build Exp-405's L2 S2 update under a reversible shared-base selector."""
from __future__ import annotations

import importlib.util
import json
import sys
import traceback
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


exp405 = load("exp405_subspaces_for_exp416", ROOT / "experiments/exp-405-bm-streaming-third-branches/third_step_subspaces.py")
exp409 = load("exp409_audit_for_exp416", ROOT / "experiments/exp-409-bm-s2-composition-audit/compose_audit.py")
exp399 = exp405.exp399
km = exp405.km
lw = exp399.exp398.lw
ar = exp399.ar
FIELD = exp405.FIELD

exp413 = load("exp413_shared_base_for_exp416", ROOT / "experiments/exp-413-controlled-s2-shared-base/controlled_s2_probe.py")
exp416 = load("exp416_shared_base_for_exp422", ROOT / "experiments/exp-416-l1-selector-schedule/l1_selector_probe.py")
ScopedPool = exp413.ScopedPool
HMRScopedControlledBuilder = exp413.HMRScopedControlledBuilder
items = exp413.items


class ReservablePool(ScopedPool):
    phase = "before controlled stage"
    last_hmr_request = None
    last_work_request = None
    last_work_stack = None

    def alloc_qubits(self, count):
        try:
            return super().alloc_qubits(count)
        except Exception:
            self.last_work_request = count
            self.last_work_stack = traceback.format_stack(limit=12)
            raise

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
            self.last_work_request = count
            self.last_work_stack = traceback.format_stack(limit=12)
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
                ancilla = next(
                    (wire for wire in self.work.work_wires
                     if wire not in [self.selector, left, middle, right]),
                    None,
                )
                if ancilla is None:
                    raise AssertionError("controlled CCX needs one distinct dirty borrowed wire")
                # Dirty-ancilla identity: the two selector/ancilla CCXs cancel
                # the ancilla's unknown initial value while preserving d.
                self.base.ccx(self.selector, ancilla, right)
                self.base.ccx(left, middle, ancilla)
                self.base.ccx(self.selector, ancilla, right)
                self.base.ccx(left, middle, ancilla)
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
                ancilla = next(
                    (wire for wire in self.work.work_wires
                     if wire not in [self.selector, left, middle, right]),
                    None,
                )
                if ancilla is None:
                    raise AssertionError("controlled CCZ needs one distinct dirty borrowed wire")
                self.base.ccz(self.selector, ancilla, right)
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
            "work_request_at_failure": pool.last_work_request,
            "work_stack": pool.last_work_stack,
            "circuit_phase_at_failure": pool.phase,
        }


def words_to_bits(words: np.ndarray) -> np.ndarray:
    return ((words[:, :, None] >> np.arange(12, dtype=np.uint16)) & 1).transpose(1, 2, 0).reshape(48, len(words)).astype(bool)


def bits_to_words(bits: np.ndarray) -> np.ndarray:
    grouped = bits.reshape(4, 12, bits.shape[1]).astype(np.uint16)
    return ((grouped * (np.uint16(1) << np.arange(12, dtype=np.uint16)[None, :, None])).sum(axis=1)).T


def controlled_divide(builder, numerator, denominator):
    builder.work.phase = "controlled L2 divide"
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


def xor_word(builder, source, target):
    for left, right in zip(source, target):
        builder.cx(left, right)


def controlled_word_xor(builder, control, source, target):
    for left, right in zip(source, target):
        builder.ccx(control, left, right)


def xor_multi_and(builder, controls, target, ladder):
    """XOR the conjunction of controls into target using clean ladder wires."""
    controls = list(controls)
    ladder = list(ladder)
    if len(controls) < 2 or len(ladder) != len(controls) - 2:
        raise AssertionError("multi-control ladder must have len(controls)-2 clean wires")
    if len(controls) == 2:
        builder.ccx(controls[0], controls[1], target)
        return
    builder.ccx(controls[0], controls[1], ladder[0])
    for index in range(2, len(controls) - 1):
        builder.ccx(ladder[index - 2], controls[index], ladder[index - 1])
    builder.ccx(ladder[-1], controls[-1], target)
    for index in reversed(range(2, len(controls) - 1)):
        builder.ccx(ladder[index - 2], controls[index], ladder[index - 1])
    builder.ccx(controls[0], controls[1], ladder[0])


def toggle_predicate(builder, controls, target, ladder, negative=()):
    for wire in negative:
        builder.x(wire)
    xor_multi_and(builder, controls, target, ladder)
    for wire in negative:
        builder.x(wire)


def l2_selector(builder, prefix, added, pool):
    """Compute C1==0, L==2, shift==1 into the clean high-L bit."""
    backup1 = added[:12]
    linear = added[24:27]
    shift = added[27:30]
    selector = linear[2]
    marker = backup1[10]

    # B1 is temporarily cleared by the caller, so its twelve clean bits can
    # hold the exact zero test and selector ladder without adding qubits.
    pool.reserve(selector)
    pool.reserve(backup1)
    try:
        exp399.exp398.zero_xor(builder, prefix[0], marker, backup1[:10])
        toggle_predicate(
            builder,
            [marker, linear[1], linear[0], shift[0], shift[1], shift[2]],
            selector,
            backup1[:4],
            negative=[linear[0], shift[1], shift[2]],
        )
        exp399.exp398.zero_xor(builder, prefix[0], marker, backup1[:10])
    except Exception:
        pool.release_reservation(selector)
        raise
    finally:
        pool.release_reservation(backup1)
    return selector


def l2_stage(builder, prefix, added, pool, selector):
    backup1 = added[:12]
    last = added[12:24]
    linear = added[24:27]
    shift = added[27:30]

    controlled_divide(builder, prefix[2], last)
    # Restore B1 while C1 is still unchanged. It was borrowed as the clean
    # twelve-wire HMR pool during the controlled divide.
    controlled_word_xor(builder.base, linear[1], prefix[0], backup1)

    # On the selected old-L2 branch C1 starts at zero. Transfer the ratio to
    # C1 and clear S2, then advance shift 1 -> 2. All gates are selector lifted.
    xor_word(builder, prefix[2], prefix[0])
    xor_word(builder, prefix[0], prefix[2])
    builder.cx(linear[1], shift[0])
    builder.cx(linear[1], shift[1])

    # L=2, shift=2 is unique to this output branch in the 768-state corpus.
    ladder = list(backup1[9:12])
    pool.reserve(ladder)
    try:
        toggle_predicate(
            builder.base,
            [linear[0], linear[1], shift[0], shift[1], shift[2]],
            selector,
            ladder[:3],
            negative=[linear[0], shift[0], shift[2]],
        )
    finally:
        pool.release_reservation(ladder)
    pool.release_reservation(selector)
    return {
        "selector_wire": str(selector),
        "input_signature": "prefix[0]==0, L==2, shift==1",
        "output_signature": "L==2, shift==2; prefix[0] may contain any ratio",
        "zero_test": "exact 12-bit prefix[0]==0, with B1 temporarily cleared and used as reversible ladder scratch",
    }


def expected_all_l0_l1_l2(values):
    baseline_prefix, baseline_added, old_l, _ = exp409.expected_state(values, None)
    expected_prefix = baseline_prefix.copy()
    expected_added = baseline_added.copy()
    for target_l in (0, 1, 2):
        prefix, added, _, selected = exp409.expected_state(values, target_l)
        expected_prefix[selected] = prefix[selected]
        expected_added[:, selected] = added[:, selected]
    return expected_prefix, expected_added, old_l


def build_attempt(max_qubits: int):
    shared_base, _, _, _, _ = exp416.build_attempt(max_qubits)

    builder = km.CircuitBuilder()
    prefix = [builder.alloc_qubits(12) for _ in range(4)]
    added = builder.alloc_qubits(30)
    builder.set_max_qubits(max_qubits)
    linear = added[24:27]
    shift = added[27:30]

    # C1 and the top three bits of C2 are zero on the selected old-L2 branch.
    # The L=2 low bit and shift bits 1:3 are zero there too. Their off-branch
    # values are harmless because the controlled wrapper borrows only on L2.
    work_wires = (
        list(prefix[0][:9]) + list(prefix[1][9:12]) + [linear[0], shift[1], shift[2]]
        + list(prefix[0][9:12]) + [added[0]] + list(added[9:12])
    )
    hmr_wires = list(added[:12])
    pool = ReservablePool(builder, work_wires, hmr_wires)
    # After Exp-416, B1 equals C1 on L1 outputs and is zero elsewhere. This
    # reversible XOR clears B1 on every corpus row and is undone after HMR.
    controlled_word_xor(builder, linear[1], prefix[0], added[:12])
    try:
        selector = l2_selector(builder, prefix, added, pool)
    except Exception as exc:
        raise BuildBlocked("reversible L2 selector", exc, pool) from exc
    controlled = AliasSafeControlledBuilder(builder, selector, pool)
    try:
        stage = l2_stage(controlled, prefix, added, pool, selector)
    except Exception as exc:
        raise BuildBlocked("controlled L2 arithmetic/HMR", exc, pool) from exc

    pool.assert_released()
    return shared_base + builder.finish_circuit(), prefix, added, pool, stage


def main() -> None:
    try:
        circuit, prefix, added, pool, stage = build_attempt(78)
    except Exception as exc:
        blocked_stage = exc.stage if isinstance(exc, BuildBlocked) else "before staged resource capture"
        result = {
        "experiment": "exp-422-l2-selector-schedule",
            "status": "BLOCKED_L2_SELECTOR_BUILD",
            "scope": "Attempted Exp-405 L2 arithmetic update under a reversible old-L2 selector on the shared Exp-399 + Exp-403 + Exp-416 base.",
            "Q_limit": 78,
            "failure": f"{type(exc).__name__}: {exc}",
            "failure_stage": blocked_stage,
            "selector_plan": "Clear B1 reversibly, compute linear[2]=[prefix[0]==0, L==2, shift==1] into the clean high-L bit, then clear from L==2, shift==2 after the suffix.",
            "resource_evidence": exc.resources if isinstance(exc, BuildBlocked) else {},
            "limitation": "No selector-controlled L2 suffix or full three-branch S2 map is claimed. This is a failure for this wrapper and selector schedule, not a lower bound on all Q78 constructions.",
        }
        (OUT / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2))
        return

    values = exp409.inputs_768()
    simulator = km.Simulator(batch_size=len(values), seed=4222026,
                             debug_print=False, counting_operations=True)
    simulator.use_same_registers_as(circuit)
    prefix_wires = km.array([q for word in prefix for q in word])
    simulator.write_across_shots(prefix_wires, words_to_bits(values))
    simulator.do(circuit)
    actual_prefix = bits_to_words(simulator.read_across_shots(prefix_wires))
    actual_added = simulator.read_across_shots(added)
    phase = np.asarray(simulator.read_phase_flipped_across_shots(), dtype=bool)
    expected_prefix, expected_added, old_l = expected_all_l0_l1_l2(values)
    off_l2 = old_l != 2
    mismatch_rows = np.flatnonzero(
        np.any(actual_prefix != expected_prefix, axis=1)
        | np.any(actual_added != expected_added, axis=0)
    )
    l2_mismatch_rows = mismatch_rows[old_l[mismatch_rows] == 2]

    def added_words(bits, row):
        return [
            sum(int(bits[offset + bit, row]) << bit for bit in range(12))
            for offset in (0, 12)
        ]

    def state_code(bits, row, offset):
        return sum(int(bits[offset + bit, row]) << bit for bit in range(3))

    first_mismatch = None
    if len(l2_mismatch_rows):
        row = int(l2_mismatch_rows[0])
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
    l2_states_match = bool(np.array_equal(actual_prefix[old_l == 2], expected_prefix[old_l == 2]) and np.array_equal(actual_added[:, old_l == 2], expected_added[:, old_l == 2]))
    off_branch_matches = bool(np.array_equal(actual_prefix[off_l2], expected_prefix[off_l2]) and np.array_equal(actual_added[:, off_l2], expected_added[:, off_l2]))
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
        "experiment": "exp-422-l2-selector-schedule",
        "status": "PASS_L2_S2_UPDATE_ON_SHARED_BASE" if passed else "MISMATCH_L2_SELECTOR_SCHEDULE",
        "failure_reasons": failure_reasons,
        "scope": "Shared Exp-399 base plus Exp-403 L0 map plus Exp-416 L1 update plus selector-controlled Exp-405 L2 S2 update.",
        "coverage": {"prefixes": int(len(values)), "old_L0": int(np.count_nonzero(old_l == 0)), "old_L1": int(np.count_nonzero(old_l == 1)), "old_L2": int(np.count_nonzero(old_l == 2))},
        "resources": {"peak_qubits": int(circuit.num_qubits), "static_paid_toffolis": int(circuit.operation_statistics().num_toffoli_like), "peak_borrowed_wires": pool.peak, "peak_hmr_scratch_wires": pool.peak_hmr},
        "selector_plan": stage,
        "verification": {
            "matches_target_model_all_768": all_states_match,
            "L2_target_cases_match": l2_states_match,
            "L2_target_mismatch_count": int(len(l2_mismatch_rows)),
            "first_L2_target_mismatch": first_mismatch,
            "off_branch_identity_matches": off_branch_matches,
            "off_branch_mismatches": int(np.count_nonzero(np.any(actual_prefix[off_l2] != expected_prefix[off_l2], axis=1) | np.any(actual_added[:, off_l2] != expected_added[:, off_l2], axis=0))),
            "off_branch_phase_flips": int(np.count_nonzero(phase[off_l2])),
            "L2_target_phase_flips": int(np.count_nonzero(phase[old_l == 2])),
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
