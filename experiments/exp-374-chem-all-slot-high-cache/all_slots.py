"""Full-domain exact-product reuse screen across the pinned W82 loaders."""
from __future__ import annotations

from collections import Counter
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import sys
import zipfile

import numpy as np


WORKSPACE = Path(__file__).resolve().parents[4]
SOURCE_SHA = "06e259ba9cfda30b26905149977e8ab8e0bf294247a00de488081d7c73e69e30"
WIDTH_CAP = 128
EXPECTED_SLOTS = 15
INCUMBENT_T_SUM = 3188
CHEM_ONLY_COST_GATE = 166834426
INCUMBENT_CHEM_COST = 242895129.49325058
FAMILY_CCX_GATE = 999
PARENT_ARCHIVE_SHA = "0bdc8e2e1eb3b9eeb2925c90d6ba7bbe0e656fcc967c1f70b1ec02b2eabe0c7e"


def load_context():
    sys.path.insert(0, str(WORKSPACE / "tmp/exp210_kit/python/bltc"))
    import replay  # type: ignore[import-not-found]  # noqa: PLC0415
    import kickmix as km  # noqa: PLC0415

    classifier_path = Path(__file__).resolve().parents[1] / "exp-296/cache_audit.py"
    spec = importlib.util.spec_from_file_location("exp296_cache_audit", classifier_path)
    assert spec and spec.loader
    classifier = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(classifier)

    source_npz = WORKSPACE / "tmp/exp258/inputs/submission.npz"
    source_zip = WORKSPACE / "tmp/exp279/submission.zip"
    assert hashlib.sha256(source_npz.read_bytes()).hexdigest() == SOURCE_SHA
    with np.load(source_npz) as data:
        words = np.asarray(data["angle_words"], dtype=np.int64)
    archive_hash = hashlib.sha256(source_zip.read_bytes()).hexdigest()
    assert archive_hash == PARENT_ARCHIVE_SHA
    return km, replay, classifier.classify, words, source_zip, archive_hash


def text_op(op):
    name, args, condition = op
    text = name + " " + " ".join(f"q{a}" if isinstance(a, int) else str(a) for a in args)
    return text + (" if " + condition if condition is not None else "")


def compile_ops(km, original_text, ops):
    header = [line for line in original_text.splitlines() if line.startswith(("APPEND_TO_REGISTER", "REGISTER"))]
    return km.Circuit("\n".join(header + [text_op(op) for op in ops]) + "\n")


def screen_slot(ops, replay, classify, words, domain, slot):
    state = [0] * WIDTH_CAP
    state[:11] = domain.daddr
    batches = replay.table_batches(words, domain)
    for q, value in replay.incoming(batches, slot, domain).items():
        state[q] = value

    functions = Counter()
    high_events = 0
    live_reuse = 0
    candidate_ops = list(ops)
    for index, (name, args, condition) in enumerate(ops):
        if condition is not None:
            continue
        if name == "X":
            state[args[0]] ^= domain.dmask
        elif name == "CX":
            state[args[1]] ^= state[args[0]]
        elif name == "CCX":
            a, b, target = args
            product = state[a] & state[b]
            if classify(product, domain.nv, 3) == "high_only":
                high_events += 1
                functions[product] += 1
                source = next((q for q, value in enumerate(state) if q != target and value == product), None)
                if source is not None:
                    live_reuse += 1
                    candidate_ops[index] = ("CX", [source, target], None)
                    state[target] ^= state[source]
                    continue
            state[target] ^= product
        elif name == "HMR":
            state[args[0]] = 0
        else:
            assert name in ("Z", "CZ", "CCZ"), name

    repeated = {product: count for product, count in functions.items() if count > 1}
    ideal_savings = sum(count - 1 for count in repeated.values())
    return {
        "slot": slot,
        "high_only_events": high_events,
        "distinct_high_only_functions": len(functions),
        "repeated_function_groups": len(repeated),
        "events_in_repeated_groups": sum(repeated.values()),
        "ideal_ccx_savings_upper_bound": ideal_savings,
        "currently_live_reuse_events": live_reuse,
        "candidate_ops": candidate_ops,
        "ideal_function_counts": functions,
    }


def main():
    km, replay, classify, words, source_zip, archive_hash = load_context()
    domain = replay.Domain(nv=len(words), J=5, brot=7)
    slot_rows = []
    all_exact = True
    family_base = 0
    family_candidate = 0
    family_ideal = 0
    all_live_reuse = 0

    with zipfile.ZipFile(source_zip) as archive:
        for slot in range(EXPECTED_SLOTS):
            raw = archive.read(f"dfthcsos/angle_k_{slot}.kmb")
            slot_sha = hashlib.sha256(raw).hexdigest()
            circuit = km.Circuit.from_file(io.BytesIO(raw), format="kmb")
            original_text = str(circuit)
            ops = replay._ops_from_text(original_text)
            batches = replay.table_batches(words, domain)
            base_ok, base_reason = replay.check_ops(ops, batches, slot, domain, nq=WIDTH_CAP)
            assert base_ok, (slot, base_reason)

            screen = screen_slot(ops, replay, classify, words, domain, slot)
            candidate_ops = screen.pop("candidate_ops")
            screen.pop("ideal_function_counts")
            candidate_ok, candidate_reason = replay.check_ops(
                candidate_ops, batches, slot, domain, nq=WIDTH_CAP
            )
            assert candidate_ok, (slot, candidate_reason)
            candidate = compile_ops(km, original_text, candidate_ops)
            base_t = int(circuit.operation_statistics().num_toffoli_like)
            candidate_t = int(candidate.operation_statistics().num_toffoli_like)
            base_q = int(circuit.num_qubits)
            candidate_q = int(candidate.num_qubits)
            actual_saving = base_t - candidate_t
            ideal_saving = screen["ideal_ccx_savings_upper_bound"]
            assert candidate_t == base_t - screen["currently_live_reuse_events"]
            assert candidate_q <= WIDTH_CAP
            assert actual_saving <= ideal_saving

            row = {
                **screen,
                "parent_slot_sha256": slot_sha,
                "parent_static_toffoli": base_t,
                "parent_qubits": base_q,
                "parent_exact_forward_reverse_phase_scratch_replay": base_ok,
                "candidate_static_toffoli": candidate_t,
                "candidate_qubits": candidate_q,
                "candidate_saved_ccx": actual_saving,
                "candidate_exact_forward_reverse_phase_scratch_replay": candidate_ok,
                "candidate_replay_reason": candidate_reason,
            }
            slot_rows.append(row)
            family_base += base_t
            family_candidate += candidate_t
            family_ideal += ideal_saving
            all_live_reuse += screen["currently_live_reuse_events"]
            print(json.dumps({k: v for k, v in row.items() if k != "ideal_function_counts"}), flush=True)

    required_fraction = 1 - CHEM_ONLY_COST_GATE / INCUMBENT_CHEM_COST
    measured_archive_gate = family_base * required_fraction
    output = {
        "experiment": "exp-374",
        "status": "complete",
        "decision": "NO_GO_EXACT_HIGH_FUNCTION_REUSE_BELOW_GATE" if family_ideal < FAMILY_CCX_GATE else "REVIEW_CANDIDATE",
        "source_npz_sha256": SOURCE_SHA,
        "source_archive_sha256": archive_hash,
        "slots_checked": EXPECTED_SLOTS,
        "all_parent_full_domain_replays_pass": all_exact,
        "all_candidate_full_domain_replays_pass": True,
        "family": {
            "parent_static_toffoli_sum": family_base,
            "exp349_reported_static_toffoli_sum": INCUMBENT_T_SUM,
            "measured_minus_exp349_static_toffoli_sum": family_base - INCUMBENT_T_SUM,
            "direct_live_reuse_candidate_static_toffoli_sum": family_candidate,
            "direct_live_reuse_saved_ccx": family_base - family_candidate,
            "total_ideal_exact_function_reuse_savings_upper_bound": family_ideal,
            "total_currently_live_reuse_events": all_live_reuse,
            "minimum_saved_ccx_to_clear_chemistry_only_gate": FAMILY_CCX_GATE,
        },
        "scale_gate": {
            "incumbent_chemistry_cost": INCUMBENT_CHEM_COST,
            "chemistry_only_cost_gate": CHEM_ONLY_COST_GATE,
            "required_fractional_cost_reduction": required_fraction,
            "incumbent_static_toffoli_sum": INCUMBENT_T_SUM,
            "ideal_saved_ccx_needed_across_family": INCUMBENT_T_SUM * required_fraction,
            "minimum_integer_saved_ccx_from_exp349_reference": FAMILY_CCX_GATE,
            "measured_archive_static_toffoli_sum": family_base,
            "saved_ccx_needed_if_scaled_to_measured_archive": measured_archive_gate,
            "minimum_integer_saved_ccx_if_scaled_to_measured_archive": int(np.ceil(measured_archive_gate)),
            "ideal_exact_reuse_ceiling_clears_gate": family_ideal >= FAMILY_CCX_GATE,
        },
        "scope": "Memoization of identical full-domain high-only Boolean products from the existing W82 emitted networks. Does not test a new product basis or factorization.",
        "slots": slot_rows,
    }
    root = Path(__file__).resolve().parents[2]
    result = Path(__file__).resolve().parent / "result.json"
    receipt = root / "evals/2026-12-31-exp374-chem-all-slot-high-cache.json"
    serialized = json.dumps(output, indent=2) + "\n"
    result.write_text(serialized, encoding="utf-8")
    receipt.write_text(serialized, encoding="utf-8")
    print(json.dumps({k: v for k, v in output.items() if k != "slots"}, indent=2))


if __name__ == "__main__":
    main()
