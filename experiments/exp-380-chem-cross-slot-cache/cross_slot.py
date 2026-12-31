"""Hash high-only Boolean products globally across all pinned W82 slots."""
from __future__ import annotations

from collections import Counter, defaultdict
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import zipfile


SLOT_COUNT = 15
WIDTH_CAP = 128
MEASURED_ARCHIVE_CCX_GATE = 1009
EXP374_PATH = Path(__file__).resolve().parents[1] / "exp-374-chem-all-slot-high-cache/all_slots.py"


def load_exp374():
    spec = importlib.util.spec_from_file_location("exp374_high_cache", EXP374_PATH)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    exp374 = load_exp374()
    km, replay, classify, words, source_zip, archive_hash = exp374.load_context()
    domain = replay.Domain(nv=len(words), J=5, brot=7)
    packed_size = (2 * domain.nv + 7) // 8
    global_counts = Counter()
    digest_values = {}
    digest_slots = defaultdict(Counter)
    slot_rows = []
    family_parent_t = 0
    family_candidate_t = 0
    all_parent_replay = True
    all_candidate_replay = True

    with zipfile.ZipFile(source_zip) as archive:
        for slot in range(SLOT_COUNT):
            raw = archive.read(f"dfthcsos/angle_k_{slot}.kmb")
            slot_hash = hashlib.sha256(raw).hexdigest()
            parent = km.Circuit.from_file(io.BytesIO(raw), format="kmb")
            original_text = str(parent)
            ops = replay._ops_from_text(original_text)
            batches = replay.table_batches(words, domain)
            parent_ok, parent_reason = replay.check_ops(ops, batches, slot, domain, nq=WIDTH_CAP)
            assert parent_ok, (slot, parent_reason)

            screen = exp374.screen_slot(ops, replay, classify, words, domain, slot)
            candidate_ops = screen["candidate_ops"]
            candidate_ok, candidate_reason = replay.check_ops(
                candidate_ops, batches, slot, domain, nq=WIDTH_CAP
            )
            assert candidate_ok, (slot, candidate_reason)
            candidate = exp374.compile_ops(km, original_text, candidate_ops)
            parent_t = int(parent.operation_statistics().num_toffoli_like)
            candidate_t = int(candidate.operation_statistics().num_toffoli_like)
            assert candidate_t == parent_t - screen["currently_live_reuse_events"]
            assert int(candidate.num_qubits) <= WIDTH_CAP

            unique = screen["ideal_function_counts"]
            for product, count in unique.items():
                raw_bits = product.to_bytes(packed_size, "little")
                digest = hashlib.sha256(raw_bits).hexdigest()
                prior = digest_values.setdefault(digest, product)
                assert prior == product, "SHA-256 collision in packed truth functions"
                global_counts[digest] += count
                digest_slots[digest][slot] += count

            slot_rows.append({
                "slot": slot,
                "parent_slot_sha256": slot_hash,
                "high_only_events": screen["high_only_events"],
                "distinct_functions_within_slot": len(unique),
                "within_slot_repeated_groups": screen["repeated_function_groups"],
                "currently_live_reuse_events": screen["currently_live_reuse_events"],
                "global_unique_functions_seen_in_slot": len(unique),
                "global_colliding_functions_shared_with_another_slot": None,
                "parent_static_toffoli": parent_t,
                "candidate_static_toffoli": candidate_t,
                "candidate_qubits": int(candidate.num_qubits),
                "parent_exact_full_domain_replay": parent_ok,
                "candidate_exact_full_domain_replay": candidate_ok,
            })
            family_parent_t += parent_t
            family_candidate_t += candidate_t
            all_parent_replay &= parent_ok
            all_candidate_replay &= candidate_ok

    shared_hashes = {digest for digest, counts in digest_slots.items() if len(counts) > 1}
    for row in slot_rows:
        slot = row["slot"]
        row["global_colliding_functions_shared_with_another_slot"] = sum(
            1 for digest, counts in digest_slots.items() if slot in counts and digest in shared_hashes
        )

    all_events = sum(global_counts.values())
    ideal_global_savings = sum(count - 1 for count in global_counts.values() if count > 1)
    cross_slot_savings = sum(
        sum(counts.values()) - 1 for digest, counts in digest_slots.items() if digest in shared_hashes
    )
    output = {
        "experiment": "exp-380",
        "status": "complete",
        "decision": "NO_GO_CROSS_SLOT_CACHE_NOT_PERSISTENT_OR_BELOW_GATE",
        "source_npz_sha256": exp374.SOURCE_SHA,
        "source_archive_sha256": archive_hash,
        "slots_checked": SLOT_COUNT,
        "truth_function_domain": "all 1,219 legal addresses in forward and reverse passes",
        "packed_function_hash": "SHA-256 over each exact 2*nv-bit Boolean truth table; digest collisions checked against the full integer mask",
        "per_slot_source_wire_live_across_slot_boundary": False,
        "reason_no_cross_slot_candidate": "Each angle_k_i.kmb is a separate verifier member with fresh registers and zero scratch at entry; a wire cannot persist from one member into another.",
        "family": {
            "total_high_only_product_events": all_events,
            "globally_distinct_high_only_functions": len(global_counts),
            "functions_occurring_in_multiple_slots": len(shared_hashes),
            "events_in_cross_slot_shared_functions": cross_slot_savings + len(shared_hashes),
            "ideal_cross_slot_savings_if_one_cache_could_persist": cross_slot_savings,
            "ideal_global_exact_reuse_savings_if_one_cache_could_persist": ideal_global_savings,
            "actual_safe_cross_slot_reuse_events": 0,
            "parent_static_toffoli_sum": family_parent_t,
            "direct_live_candidate_static_toffoli_sum": family_candidate_t,
            "direct_live_candidate_saved_ccx": family_parent_t - family_candidate_t,
            "minimum_saved_ccx_gate_for_measured_archive": MEASURED_ARCHIVE_CCX_GATE,
        },
        "replay": {
            "all_parent_full_domain_forward_reverse_phase_scratch_checks_pass": all_parent_replay,
            "all_candidate_full_domain_forward_reverse_phase_scratch_checks_pass": all_candidate_replay,
        },
        "decision_basis": {
            "persistent_cross_slot_cache_supported_by_submission_contract": False,
            "same_slot_exact_reuse_from_exp374": 0,
            "measured_archive_gate_ccx": MEASURED_ARCHIVE_CCX_GATE,
            "cross_slot_cache_class_can_clear_gate": False,
        },
        "scope": "Global exact-function hash screen plus already-live per-slot substitution. No persistent cross-member cache or alternate product basis is built.",
        "slots": slot_rows,
    }
    root = Path(__file__).resolve().parents[2]
    serialized = json.dumps(output, indent=2) + "\n"
    (Path(__file__).resolve().parent / "result.json").write_text(serialized, encoding="utf-8")
    (root / "evals/2026-12-31-exp380-chem-cross-slot-cache.json").write_text(serialized, encoding="utf-8")
    print(json.dumps({k: v for k, v in output.items() if k != "slots"}, indent=2))


if __name__ == "__main__":
    main()
