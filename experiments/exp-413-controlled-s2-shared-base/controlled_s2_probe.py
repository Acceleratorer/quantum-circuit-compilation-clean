"""Try the Exp-411 controlled inverse wrapper on the shared S2 base."""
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


exp403 = load("exp403_l0_for_exp413", ROOT / "experiments/exp-403-bm-streaming-third-step/third_step_l0.py")
exp405 = load("exp405_subspaces_for_exp413", ROOT / "experiments/exp-405-bm-streaming-third-branches/third_step_subspaces.py")
exp409 = load("exp409_audit_for_exp413", ROOT / "experiments/exp-409-bm-s2-composition-audit/compose_audit.py")
exp399 = exp405.exp399
km = exp405.km
lw = exp399.exp398.lw
ar = exp399.ar
FIELD = exp405.FIELD

exp411 = load("exp411_controlled_hmr_for_exp413", ROOT / "experiments/exp-411-controlled-hmr-feasibility/controlled_hmr_probe.py")
ControlledBuilder = exp411.ControlledBuilder
items = exp411.items


class ScopedPool:
    """Track branch-local work separately from universally clean HMR wires."""

    def __init__(self, base, work_wires, hmr_wires):
        self.base = base
        self.work_wires = list(work_wires)
        self.hmr_wires = list(hmr_wires)
        self.in_use = []
        self.peak = 0
        self.peak_hmr = 0
        self.hmr_allocations = 0

    def _alloc(self, count: int, candidates, kind: str):
        available = [wire for wire in candidates if wire not in self.in_use]
        if count > len(available):
            raise AssertionError(
                f"need {count} clean {kind} wires; only {len(available)} remain "
                f"({len(candidates)} candidates, {len(self.in_use)} currently borrowed)"
            )
        result = km.array(available[:count])
        self.in_use.extend(list(result))
        self.peak = max(self.peak, len(self.in_use))
        if kind == "HMR scratch":
            self.peak_hmr = max(self.peak_hmr, count)
            self.hmr_allocations += 1
        return result

    def alloc_qubits(self, count: int):
        return self._alloc(count, self.work_wires, "branch-local work")

    def alloc_hmr(self, count: int):
        return self._alloc(count, self.hmr_wires, "HMR scratch")

    def free(self, value):
        flat = items(value)
        if all(isinstance(item, km.q) for item in flat):
            for item in flat:
                index = next((i for i, active in enumerate(self.in_use) if active == item), None)
                if index is None:
                    raise AssertionError(f"free of unborrowed qubit {item}")
                self.in_use.pop(index)
        else:
            self.base.free(value)

    def assert_released(self):
        if self.in_use:
            raise AssertionError(f"borrowed wires remain live: {len(self.in_use)}")


class HMRScopedControlledBuilder(ControlledBuilder):
    """Use only all-branch-clean wires as the unconditional HMR target."""

    def hmr(self, target, output):
        source = items(target)
        scratch = self.work.alloc_hmr(len(source))
        for left, right in zip(source, scratch):
            self.base.ccx(self.selector, left, right)
            self.base.ccx(self.selector, right, left)
            self.base.ccx(self.selector, left, right)
        self.base.hmr(scratch, output)
        self.work.free(scratch)


def words_to_bits(words: np.ndarray) -> np.ndarray:
    return ((words[:, :, None] >> np.arange(12, dtype=np.uint16)) & 1).transpose(1, 2, 0).reshape(48, len(words)).astype(bool)


def bits_to_words(bits: np.ndarray) -> np.ndarray:
    grouped = bits.reshape(4, 12, bits.shape[1]).astype(np.uint16)
    return ((grouped * (np.uint16(1) << np.arange(12, dtype=np.uint16)[None, :, None])).sum(axis=1)).T


def expected_after_l0(values: np.ndarray):
    expected_prefix, expected_added, old_l, l0_selected = exp409.expected_state(values, 0)
    baseline_prefix, baseline_added, _, _ = exp409.expected_state(values, None)
    expected_prefix[~l0_selected] = baseline_prefix[~l0_selected]
    expected_added[:, ~l0_selected] = baseline_added[:, ~l0_selected]
    return expected_prefix, expected_added, old_l, l0_selected


def build_controlled_l1_roundtrip():
    """Apply controlled HMR cleanup to old-L1 last discrepancy only."""
    base_path = OUT / "base_for_build.kmb"
    exp399.KMB = base_path
    base, _, _, _ = exp399.build()
    base_path.unlink(missing_ok=True)
    l0_stage = exp403.build_branch_stage()[0]

    builder = km.CircuitBuilder()
    prefix = [builder.alloc_qubits(12) for _ in range(4)]
    added = builder.alloc_qubits(30)
    linear = added[24:27]
    shift = added[27:30]
    # After L0's map, shift[1] is 1 exactly for the old-L1 branch.
    selector = shift[1]
    work_wires = list(prefix[1]) + [shift[2], linear[1], shift[0]] + list(added[:12])
    # B1 and the high L bit are clean across all 768 base states. Other
    # stage-local wires may be live off-branch, so unconditional HMR cannot
    # borrow them.
    hmr_wires = list(added[:12]) + [linear[2]]
    pool = ScopedPool(builder, work_wires, hmr_wires)
    controlled = HMRScopedControlledBuilder(builder, selector, pool)
    try:
        transcript = lw.inverse_stream_forward(controlled, added[12:24])
        ar.inverse_inplace_reverse(controlled, added[12:24], transcript)
        pool.assert_released()
    except Exception as exc:
        return None, {
            "build_error": f"{type(exc).__name__}: {exc}",
            "peak_borrowed_wires_before_failure": pool.peak,
            "work_candidate_wires": len(work_wires),
            "universally_clean_hmr_wires": len(hmr_wires),
            "hmr_allocations_completed": pool.hmr_allocations,
            "peak_hmr_scratch_wires": pool.peak_hmr,
            "borrowed_wires_live_at_failure": len(pool.in_use),
        }
    circuit = base + l0_stage + builder.finish_circuit()
    return (circuit, prefix, added, pool), None


def main() -> None:
    attempt, failure = build_controlled_l1_roundtrip()
    if failure:
        result = {
            "experiment": "exp-413-controlled-s2-shared-base",
            "status": "BLOCKED_CONTROLLED_L1_HMR_WORKSPACE",
            "scope": "First controlled L1 cleanup operation only: inverse_stream_forward(last) followed by inverse_inplace_reverse(last), on top of shared Exp-399 base plus Exp-403 L0 map.",
            "attempted_peak_qubits": 78,
            "selector": "Existing shift[1] wire; after the L0 map it is one only for old-L1 inputs and zero for old-L0/L2 inputs.",
            "resource_failure": failure,
            "limitation": "The L1 S2 arithmetic suffix and L2 suffix were not appended after this first controlled cleanup build failed. This is a measured workspace failure for this wrapper/layout, not a lower bound or proof no Q78 shared map exists.",
        }
        (OUT / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2))
        return

    circuit, prefix, added, pool = attempt
    values = exp409.inputs_768()
    simulator = km.Simulator(batch_size=len(values), seed=4132026,
                             debug_print=False, counting_operations=True)
    simulator.use_same_registers_as(circuit)
    prefix_wires = km.array([q for word in prefix for q in word])
    simulator.write_across_shots(prefix_wires, words_to_bits(values))
    simulator.do(circuit)
    actual_prefix = bits_to_words(simulator.read_across_shots(prefix_wires))
    actual_added = simulator.read_across_shots(added)
    phase = np.asarray(simulator.read_phase_flipped_across_shots(), dtype=bool)
    expected_prefix, expected_added, old_l, selected_l0 = expected_after_l0(values)
    off_l1 = old_l != 1
    result = {
        "experiment": "exp-413-controlled-s2-shared-base",
        "status": "PASS_CONTROLLED_L1_CLEANUP_ROUNDTRIP_ONLY",
        "scope": "Controlled inverse-stream roundtrip on the old-L1 last-discrepancy register; this preserves the shared base-plus-L0 state and is not the full L1 S2 arithmetic update.",
        "coverage": {
            "prefixes": int(len(values)),
            "old_L0": int(np.count_nonzero(old_l == 0)),
            "old_L1": int(np.count_nonzero(old_l == 1)),
            "old_L2": int(np.count_nonzero(old_l == 2)),
        },
        "selector": "Existing shift[1] wire; after the L0 map it is one exactly on the old-L1 branch.",
        "resources": {
            "peak_qubits": int(circuit.num_qubits),
            "static_paid_toffolis": int(circuit.operation_statistics().num_toffoli_like),
            "peak_borrowed_wires": pool.peak,
            "universally_clean_hmr_wires": len(pool.hmr_wires),
            "peak_hmr_scratch_wires": pool.peak_hmr,
        },
        "verification": {
            "matches_base_plus_l0_model_all_768": bool(np.array_equal(actual_prefix, expected_prefix) and np.array_equal(actual_added, expected_added)),
            "off_branch_identity_after_l0_matches": bool(np.array_equal(actual_prefix[off_l1], expected_prefix[off_l1]) and np.array_equal(actual_added[:, off_l1], expected_added[:, off_l1])),
            "off_branch_mismatches": int(np.count_nonzero(np.any(actual_prefix[off_l1] != expected_prefix[off_l1], axis=1) | np.any(actual_added[:, off_l1] != expected_added[:, off_l1], axis=0))),
            "off_branch_phase_flips": int(np.count_nonzero(phase[off_l1])),
            "total_phase_flips": int(np.count_nonzero(phase)),
            "S3_preserved": bool(np.array_equal(actual_prefix[:, 3], values[:, 3])),
            "borrowed_scratch_released": not bool(pool.in_use),
            "temporary_L_bit_clean": not bool(np.any(actual_added[26])),
        },
        "limitation": "This only probes the selector-controlled cleanup roundtrip; it does not implement the L1 or L2 S2 update. No Q78 impossibility is claimed.",
    }
    (OUT / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
