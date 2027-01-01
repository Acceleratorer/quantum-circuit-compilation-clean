"""Build and verify the reversible p2 quotient/cleanup island on the 768-row corpus."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np


sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
ARITHMETIC = ROOT / "src/dqi/pro_q2_897/exp/arithmetic"
sys.path.insert(0, str(ARITHMETIC))
KMB = OUT / "p2_quotient_cleanup.kmb"
RECEIPT = OUT / "result.json"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


exp417 = load_module(
    "exp427_exp417", ROOT / "experiments/exp-417-p2-wrapper-workspace-audit/p2_workspace_audit.py"
)
exp406 = load_module(
    "exp427_exp406", ROOT / "experiments/exp-406-pivot-code-decoder/pivot_code_decoder.py"
)
exp411 = load_module(
    "exp427_exp411", ROOT / "experiments/exp-411-controlled-hmr-feasibility/controlled_hmr_probe.py"
)
exp424 = load_module(
    "exp427_exp424", ROOT / "experiments/exp-424-p2-serial-hmr-probe/p2_selective_probe.py"
)
exp415 = load_module(
    "exp427_exp415", ROOT / "experiments/exp-415-selective-bm-decoder/selective_decoder.py"
)
division = load_module(
    "exp427_division", ROOT / "src/dqi/pro_q2_897/exp/arithmetic/division.py"
)

exp407 = exp417.exp407
km = exp411.km
ar = exp411.lw.ar
FIELD = exp417.FIELD
P2_SIGNATURE = (2, 2)
P2_FLAG_BITS = (0, 1, 0, 0, 1, 0)
SELECTOR_INDEX = 31  # words[2][7], globally zero in the input corpus
HMR_INDEX = 33       # words[2][9], globally zero in the input corpus


def packed_bits(words: np.ndarray, added: np.ndarray) -> np.ndarray:
    word_bits = ((words[:, :, None] >> np.arange(12, dtype=np.uint16)) & 1)
    return np.concatenate((word_bits.reshape(len(words), 48), added), axis=1).astype(np.uint8)


def dirty_wires(wires, controls, target):
    excluded = {id(wire) for wire, _ in controls}
    excluded.add(id(target))
    return [wire for wire in wires if id(wire) not in excluded]


def branch_pattern(added):
    return [(added[24 + bit], value) for bit, value in enumerate(P2_FLAG_BITS)]


class DirtySerialHMRControlledBuilder(exp424.SerialHMRControlledBuilder):
    """Avoid a clean ancilla for selector-controlled Toffoli operations."""

    def __init__(self, base, selector, work, hmr_wire, all_wires):
        super().__init__(base, selector, work, hmr_wire)
        self.all_wires = list(all_wires)

    def ccx(self, control1, control2, target):
        for left, middle, right in zip(
            exp411.items(control1), exp411.items(control2), exp411.items(target), strict=True
        ):
            if all(isinstance(wire, km.q) for wire in (left, middle, right)):
                excluded = {str(self.selector), str(left), str(middle), str(right)}
                borrowed = next(
                    (wire for wire in self.all_wires if str(wire) not in excluded), None
                )
                if borrowed is None:
                    raise AssertionError("controlled CCX has no dirty borrowed wire")
                exp415.mcx_dirty(
                    self.base, [self.selector, left, middle], right, [borrowed]
                )
            else:
                super().ccx(left, middle, right)


def mul_xor_safe(pool, builder, left, right, target):
    """Keep live field registers out of the borrowed scratch allocator."""
    live = {str(wire) for group in (left, right, target) for wire in group}
    reserved = [wire for wire in pool.available if str(wire) in live]
    pool.available = [wire for wire in pool.available if str(wire) not in live]
    try:
        ar.mul_xor(builder, left, right, target)
    finally:
        pool.available.extend(reserved)


def pool_reserve(pool, wires):
    """Hold already allocated circuit wires away from the scratch pool."""
    live = {str(wire) for wire in wires}
    reserved = [wire for wire in pool.available if str(wire) in live]
    if len(reserved) != len(live):
        raise AssertionError(f"could not reserve {len(live)} distinct workspace wires")
    pool.available = [wire for wire in pool.available if str(wire) not in live]
    pool.in_use.extend(reserved)
    pool.peak = max(pool.peak, len(pool.in_use))


def cube_xor_controlled(builder, source, target, square_columns, workspace):
    """XOR source^3 into target with four controlled scratch wires."""
    if len(workspace) != 4:
        raise AssertionError("controlled cube needs four scratch wires")
    parity_x, parity_square, and_scratch, product_scratch = list(workspace)
    selector = builder.selector
    base = builder.base
    for mask, output in ar.tensor(len(source)):
        x_bits = list(ar.bits(mask))
        square_mask = 0
        for source_index, column in enumerate(square_columns):
            if (mask & column).bit_count() & 1:
                square_mask |= 1 << source_index
        square_bits = list(ar.bits(square_mask))
        for bit in x_bits:
            builder.cx(source[bit], parity_x)
        for bit in square_bits:
            builder.cx(source[bit], parity_square)

        # The dirty work bits are changed and restored off-branch; every
        # output update remains guarded by the selector.
        base.ccx(parity_x, parity_square, and_scratch)
        base.ccx(selector, and_scratch, product_scratch)
        for bit in ar.bits(output):
            base.ccx(selector, product_scratch, target[bit])
        base.ccx(selector, and_scratch, product_scratch)
        base.ccx(parity_x, parity_square, and_scratch)

        for bit in reversed(square_bits):
            builder.cx(source[bit], parity_square)
        for bit in reversed(x_bits):
            builder.cx(source[bit], parity_x)


def prepare_corpus():
    prefixes, gf4_count, gf12_count = exp407.checked_prefixes()
    states = [exp407.bm.bm_prefix_states(prefix, FIELD)[-1].key() for prefix in prefixes]
    input_words = np.empty((len(states), 4), dtype=np.uint16)
    input_added = np.empty((len(states), 30), dtype=np.uint8)
    expected_words = np.empty_like(input_words)
    expected_added = np.empty_like(input_added)
    target_mask = np.asarray([(state[2], state[3]) == P2_SIGNATURE for state in states])
    denominators = []

    for index, state in enumerate(states):
        words, added = exp407.state_register(state)
        input_words[index] = words
        input_added[index] = added
        expected_words[index] = words
        expected_added[index] = added
        if target_mask[index]:
            q, (code, flags) = exp417.p2_formula(state)
            direct_code, direct_flags = exp406.pivot_code_from_state(state, FIELD)
            assert tuple(code) == tuple(direct_code)
            assert tuple(flags) == tuple(direct_flags) == (0, 0, 0)
            expected_words[index] = np.asarray(code, dtype=np.uint16)
            expected_added[index] = 0
            denominators.append(q)

    assert int(target_mask.sum()) == 648
    assert int((~target_mask).sum()) == 120
    assert len(set(denominators)) == 483 and all(denominators)

    input_bits = packed_bits(input_words, input_added)
    target_bits = packed_bits(expected_words[target_mask], expected_added[target_mask])
    global_zero = [index for index in range(78) if not np.any(input_bits[:, index])]
    target_zero = [index for index in range(78) if not np.any(input_bits[target_mask, index])]
    assert SELECTOR_INDEX in global_zero and HMR_INDEX in global_zero
    assert SELECTOR_INDEX in target_zero and HMR_INDEX in target_zero

    # The two set p2 flag bits can be cleared without a live selector only if
    # their other five signature bits identify the same 648-row target subset.
    unique_flag_clear = {}
    for flag_index in (25, 28):
        pattern = [
            (bit, P2_FLAG_BITS[bit - 24])
            for bit in range(24, 30)
            if bit != flag_index
        ]
        matched = [
            row for row, state in enumerate(states)
            if all(int(input_added[row, bit]) == value for bit, value in pattern)
        ]
        if matched != np.flatnonzero(target_mask).tolist():
            raise RuntimeError(
                f"cannot clear p2 flag {flag_index} after selector handoff: "
                f"five-bit signature selects {len(matched)} corpus rows"
            )
        unique_flag_clear[str(flag_index)] = len(matched)

    return {
        "prefixes": prefixes,
        "states": states,
        "input_words": input_words,
        "input_added": input_added,
        "expected_words": expected_words,
        "expected_added": expected_added,
        "target_mask": target_mask,
        "gf4_count": gf4_count,
        "gf12_count": gf12_count,
        "global_zero": global_zero,
        "target_zero": target_zero,
        "unique_flag_clear": unique_flag_clear,
        "denominators": denominators,
    }


def build_stage(corpus):
    builder = km.CircuitBuilder()
    words = [builder.alloc_qubits(12) for _ in range(4)]
    added = builder.alloc_qubits(30)
    wires = [qubit for word in words for qubit in word] + list(added)
    selector = wires[SELECTOR_INDEX]
    hmr_wire = wires[HMR_INDEX]
    target_clean = corpus["target_zero"]
    work_wires = [wires[index] for index in target_clean
                  if index not in {SELECTOR_INDEX, HMR_INDEX}]
    assert len(work_wires) == 26

    controls = branch_pattern(added)
    exp415.mcx_pattern(builder, controls, selector, dirty_wires(wires, controls, selector))
    # The selector identifies exactly the p2 rows in this checked corpus.
    # Clear the two set signature bits now so they can hold t[7] and t[9]
    # while the selector and serial-HMR wire are still needed by arithmetic.
    builder.cx(selector, added[25])
    builder.cx(selector, added[28])
    work_indices = [73, 76] + [
        index for index in target_clean
        if index not in {SELECTOR_INDEX, HMR_INDEX, 73, 76}
    ]
    work_wires = [wires[index] for index in work_indices]
    pool = exp411.ScratchPool(builder, km.array(work_wires))
    controlled = DirtySerialHMRControlledBuilder(
        builder, selector, pool, hmr_wire, wires
    )

    alpha, q = words[0], words[1]
    r, last = added[:12], added[12:24]
    identity = [1 << bit for bit in range(12)]
    square = ar.square_columns(12)

    # In-place reversible forward map of C1,C2,B1,last into alpha,q,r,a.
    for left, target in zip(r, alpha):
        controlled.cx(left, target)
    mul_xor_safe(pool, controlled, alpha, r, q)

    inverse_target = words[3]
    pool_reserve(pool, inverse_target)
    inverse_q = ar.inverse(controlled, q, target=inverse_target)
    # Reserve the two cleared p2 marker wires only after inverse construction
    # has finished using the full borrowed pool as transient workspace.
    temporary_t = km.array([wires[73], wires[76]])
    pool_reserve(pool, temporary_t)
    t = list(words[2])
    t[7], t[9] = temporary_t[0], temporary_t[1]
    temporary_a = controlled.alloc_qubits(12)
    mul_xor_safe(pool, controlled, last, inverse_q, temporary_a)
    controlled.swap(last, temporary_a)
    mul_xor_safe(pool, controlled, last, q, temporary_a)
    controlled.free(temporary_a)

    # The t register is temporary u storage while inverse_q lives in word 3.
    # Keep its ten ordinary output wires out of the arithmetic scratch pool.
    t_data = [t[index] for index in range(12) if index not in (7, 9)]
    pool_reserve(pool, t_data)
    mul_xor_safe(pool, controlled, alpha, q, t)
    cube_work = controlled.alloc_qubits(4)
    cube_xor_controlled(controlled, r, t, square, cube_work)
    controlled.free(cube_work)
    cube_work = controlled.alloc_qubits(4)
    cube_xor_controlled(controlled, r, t, square, cube_work)
    controlled.free(cube_work)
    mul_xor_safe(pool, controlled, t, inverse_q, alpha)
    cube_work = controlled.alloc_qubits(4)
    cube_xor_controlled(controlled, r, t, square, cube_work)
    controlled.free(cube_work)

    # Move the completed u word aside, then let inverse erasure reuse t and
    # marker workspace before those registers receive their final outputs.
    controlled.swap(t, alpha)
    pool.free(t_data)
    controlled.free(temporary_t)
    division.erase_inverse_releasing(controlled, q, inverse_q)

    controlled.swap(alpha, inverse_target)
    controlled.swap(alpha, last)

    temporary_t = km.array([wires[73], wires[76]])
    pool_reserve(pool, temporary_t)
    pool_reserve(pool, t_data)
    ar.linear_xor(controlled, r, t, square)
    ar.linear_xor(controlled, q, t, identity)
    controlled.swap(q, r)
    ar.linear_xor(controlled, t, r, identity)
    ar.linear_xor(controlled, q, r, square)

    # Finish the two t bits withheld for selector/HMR workspace.
    controlled.cx(temporary_t[1], hmr_wire)
    # The two borrowed wires occupy flag positions 25 and 28, so the
    # remaining four zero-valued signature bits distinguish the target rows.
    marker_controls = [
        (added[index], P2_FLAG_BITS[index - 24])
        for index in range(24, 30)
        if index not in (25, 28)
    ]
    exp415.mcx_pattern(
        builder, marker_controls, selector,
        dirty_wires(wires, marker_controls, selector),
    )
    exp415.mcx_pattern(
        builder, marker_controls + [(temporary_t[0], 1)], selector,
        dirty_wires(wires, marker_controls + [(temporary_t[0], 1)], selector),
    )

    # The borrowed t bits are now duplicated into their output positions.
    # XOR them back so the pool is clean on the target branch and untouched off it.
    builder.cx(hmr_wire, temporary_t[1])
    builder.cx(selector, temporary_t[0])
    controlled.free(temporary_t)
    pool.free(t_data)
    pool.assert_released()
    circuit = builder.finish_circuit()
    return circuit, words, added, pool.peak


def main() -> None:
    corpus = prepare_corpus()
    circuit, words, added, peak_work = build_stage(corpus)
    word_wires = km.array([qubit for word in words for qubit in word])
    simulator = km.Simulator(
        batch_size=len(corpus["states"]), seed=4272026,
        debug_print=False, counting_operations=True,
    )
    simulator.use_same_registers_as(circuit)
    simulator.write_across_shots(word_wires, exp407.words_to_bits(corpus["input_words"]))
    simulator.write_across_shots(km.array(list(added)), corpus["input_added"].T.astype(bool))
    simulator.do(circuit)

    actual_words = exp407.bits_to_words(simulator.read_across_shots(word_wires))
    actual_added = np.asarray(simulator.read_across_shots(added), dtype=np.uint8).T
    phase = np.asarray(simulator.read_phase_flipped_across_shots(), dtype=bool)
    row_matches = np.all(actual_words == corpus["expected_words"], axis=1)
    row_matches &= np.all(actual_added == corpus["expected_added"], axis=1)
    target = corpus["target_mask"]
    workspace_indices = sorted(set(corpus["target_zero"]) - {SELECTOR_INDEX, HMR_INDEX}
                               - set(range(24, 48)))
    workspace_bits = np.asarray(simulator.read_across_shots(km.array([km.q(i) for i in workspace_indices])))
    workspace_clean = not bool(np.any(workspace_bits[:, target]))
    phase_flips = int(np.count_nonzero(phase))
    target_matches = bool(np.all(row_matches[target]))
    off_branch_identity = bool(np.all(row_matches[~target]))
    target_added_clean = not bool(np.any(actual_added[target]))

    assert int(circuit.num_qubits) == 78
    assert target_matches and off_branch_identity and target_added_clean
    assert workspace_clean and phase_flips == 0

    circuit.to_file(str(KMB), format="kmb")
    with KMB.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    dynamic_total = int(simulator.operation_statistics().num_toffoli_like)
    result = {
        "experiment": "exp-427-p2-quotient-cleanup",
        "status": "PASS_REVERSIBLE_P2_QUOTIENT_CLEANUP_Q78",
        "scope": "Corpus-scoped reversible p2 BM-state-to-pivot-code island. It uses the q-dependent field quotient and preserves all 120 off-branch checked states. No arbitrary-state or selector-superposition claim is made.",
        "formula": {
            "branch": "L=2, shift=2",
            "r": "B1",
            "alpha": "C1 + r",
            "q": "C2 + alpha*r",
            "a": "last/q",
            "t": "q + r^2",
            "u": "alpha*q + r^3",
            "target_flags": "000",
        },
        "coverage": {
            "GF4_exhaustive_embedded_prefixes": corpus["gf4_count"],
            "GF2_12_prefixes": corpus["gf12_count"],
            "checked_BM_states": len(corpus["states"]),
            "p2_targets": int(target.sum()),
            "off_branch_states": int((~target).sum()),
            "distinct_nonzero_q_values": len(set(corpus["denominators"])),
            "flag_clear_subsignature_rows": corpus["unique_flag_clear"],
        },
        "verification": {
            "target_pivot_codes_match_exp406": target_matches,
            "target_added_wires_clean": target_added_clean,
            "off_branch_exact_identity": off_branch_identity,
            "borrowed_nonoutput_workspace_clean": workspace_clean,
            "phase_flips": phase_flips,
            "all_768_rows_match": bool(np.all(row_matches)),
            "selector_superposition": "not tested; basis-state corpus only",
        },
        "resources": {
            "peak_qubits": int(circuit.num_qubits),
            "target_clean_borrow_pool_wires": len(corpus["target_zero"]) - 2,
            "peak_borrowed_work_wires": peak_work,
            "static_paid_toffolis": int(circuit.operation_statistics().num_toffoli_like),
            "dynamic_paid_toffolis_total_over_768_rows": dynamic_total,
            "dynamic_paid_toffolis_mean_per_row": dynamic_total / len(corpus["states"]),
            "kmb": KMB.name,
            "sha256": digest,
        },
        "limitations": [
            "The circuit is specialized to the checked 768-row BM-state corpus, not all valid or arbitrary BM states.",
            "No selector-superposition evolution, full BM prefix circuit, full DQI circuit, official verifier, or Kaggle score was tested.",
        ],
    }
    RECEIPT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
