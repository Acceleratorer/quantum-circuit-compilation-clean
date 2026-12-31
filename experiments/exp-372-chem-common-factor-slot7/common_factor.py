"""Search slot 7 for exact common-factor Toffoli pair reductions."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
import zipfile

import numpy as np


WORKSPACE = Path(__file__).resolve().parents[4]
SOURCE_SHA = "06e259ba9cfda30b26905149977e8ab8e0bf294247a00de488081d7c73e69e30"
PARENT_SLOT_SHA = "2537d3fa0f328ba7a974719b6dddfa39368dfb485d799767e9805973118a3fbd"
SLOT = 7
WIDTH_CAP = 128
MIN_SCALE_SAVING = 67


def text_op(op):
    name, args, condition = op
    text = name + " " + " ".join(f"q{a}" if isinstance(a, int) else str(a) for a in args)
    return text + (" if " + condition if condition is not None else "")


def load_context():
    sys.path.insert(0, str(WORKSPACE / "tmp/exp210_kit/python/bltc"))
    import replay  # type: ignore[import-not-found]  # noqa: PLC0415
    import kickmix as km  # noqa: PLC0415

    source_npz = WORKSPACE / "tmp/exp258/inputs/submission.npz"
    source_zip = WORKSPACE / "tmp/exp279/submission.zip"
    assert hashlib.sha256(source_npz.read_bytes()).hexdigest() == SOURCE_SHA
    with np.load(source_npz) as data:
        words = np.asarray(data["angle_words"], dtype=np.int64)
    with zipfile.ZipFile(source_zip) as archive:
        raw = archive.read(f"dfthcsos/angle_k_{SLOT}.kmb")
    assert hashlib.sha256(raw).hexdigest() == PARENT_SLOT_SHA
    circuit = km.Circuit.from_file(__import__("io").BytesIO(raw), format="kmb")
    original_text = str(circuit)
    ops = replay._ops_from_text(original_text)
    domain = replay.Domain(nv=len(words), J=5, brot=7)
    batches = replay.table_batches(words, domain)
    ok, reason = replay.check_ops(ops, batches, SLOT, domain, nq=WIDTH_CAP)
    assert ok, reason
    return km, replay, circuit, original_text, ops, domain, batches


def segments(ops):
    start = 0
    for i, (name, _args, condition) in enumerate(ops):
        if condition is not None or name not in ("X", "CX", "CCX"):
            if start < i:
                yield start, i
            start = i + 1
    if start < len(ops):
        yield start, len(ops)


def pair_candidates(ops):
    """Two CCXs on one target factor when a control is shared and intervening
    gates commute with all four wires. Phase/HMR boundaries split segments.
    """
    candidates = []
    for lo, hi in segments(ops):
        ccxs = [i for i in range(lo, hi) if ops[i][0] == "CCX"]
        for x, i in enumerate(ccxs):
            ai, bi, target = ops[i][1]
            controls_i = {ai, bi}
            for j in ccxs[x + 1:]:
                aj, bj, target_j = ops[j][1]
                if target_j != target:
                    continue
                controls_j = {aj, bj}
                common = controls_i & controls_j
                if len(common) != 1:
                    continue
                common_wire = next(iter(common))
                p = next(iter(controls_i - common))
                q = next(iter(controls_j - common))
                touched = {common_wire, p, q, target}
                independent = True
                for middle in ops[i + 1:j]:
                    if any(isinstance(a, int) and a in touched for a in middle[1]):
                        independent = False
                        break
                if independent:
                    candidates.append({"start": i, "end": j, "common": common_wire,
                                       "p": p, "q": q, "target": target})
    return candidates


def maximum_nonoverlap(candidates):
    selected = []
    last_end = -1
    for item in sorted(candidates, key=lambda x: (x["end"], x["start"])):
        if item["start"] > last_end:
            selected.append(item)
            last_end = item["end"]
    return selected


def apply_factorizations(ops, selected):
    insert = {}
    skip = set()
    for item in selected:
        i, j = item["start"], item["end"]
        p, q, common, target = item["p"], item["q"], item["common"], item["target"]
        # a*b XOR a*c = a*(b XOR c), with q toggled and restored around one CCX.
        insert[i] = [("CX", [p, q], None), ("CCX", [common, q, target], None),
                     ("CX", [p, q], None)]
        skip.add(j)
    out = []
    for i, op in enumerate(ops):
        if i in insert:
            out.extend(insert[i])
        if i not in skip and i not in insert:
            out.append(op)
    return out


def compile_ops(km, original_text, ops):
    header = [line for line in original_text.splitlines() if line.startswith(("APPEND_TO_REGISTER", "REGISTER"))]
    text = "\n".join(header + [text_op(op) for op in ops]) + "\n"
    return km.Circuit(text)


def main():
    km, replay, parent, original_text, ops, domain, batches = load_context()
    candidates = pair_candidates(ops)
    selected = maximum_nonoverlap(candidates)
    candidate_ops = apply_factorizations(ops, selected)
    ok, reason = replay.check_ops(candidate_ops, batches, SLOT, domain, nq=WIDTH_CAP)
    assert ok, reason
    candidate = compile_ops(km, original_text, candidate_ops)
    parent_t = int(parent.operation_statistics().num_toffoli_like)
    candidate_t = int(candidate.operation_statistics().num_toffoli_like)
    parent_q = int(parent.num_qubits)
    candidate_q = int(candidate.num_qubits)
    assert candidate_t == parent_t - len(selected)
    assert candidate_q <= WIDTH_CAP

    incumbent_chem = 242895129.49325058
    chem_only_gate = 166834426
    required_fraction = 1 - chem_only_gate / incumbent_chem
    incumbent_t_sum = 3188
    output = {
        "experiment": "exp-372",
        "status": "complete",
        "decision": "NO_GO_COMMON_CONTROL_PAIR_FACTORING" if len(selected) < MIN_SCALE_SAVING else "CANDIDATE_NEEDS_FAMILY_SCALE_TEST",
        "slot": SLOT,
        "source_npz_sha256": SOURCE_SHA,
        "parent_slot_sha256": PARENT_SLOT_SHA,
        "factorization_identity": "a*b XOR a*c = a*(b XOR c), emitted as CX(p,q), CCX(a,q,target), CX(p,q)",
        "searched_class": "Pairs in phase-free segments with a shared control, common target, and only intervening gates disjoint from all involved wires",
        "admissible_pairs_found": len(candidates),
        "maximum_nonoverlapping_pairs": len(selected),
        "parent": {"static_toffoli": parent_t, "qubits": parent_q, "exact_forward_reverse_phase_scratch_replay": True},
        "candidate": {
            "static_toffoli": candidate_t,
            "qubits": candidate_q,
            "saved_ccx": parent_t - candidate_t,
            "exact_forward_reverse_phase_scratch_replay": ok,
            "replay_reason": reason,
            "candidate_kmb_emitted": candidate_t < parent_t,
            "gate_count_measurement_kind": "KickMix operation_statistics().num_toffoli_like; static CCX/CCZ count",
        },
        "scale_gate": {
            "chemistry_only_cost_gate": chem_only_gate,
            "incumbent_chemistry_cost": incumbent_chem,
            "required_fractional_reduction": required_fraction,
            "incumbent_total_static_toffoli_sum": incumbent_t_sum,
            "ideal_saved_ccx_needed_across_15_slots": incumbent_t_sum * required_fraction,
            "ideal_average_saved_ccx_per_slot": incumbent_t_sum * required_fraction / 15,
            "minimum_per_slot_average_threshold": MIN_SCALE_SAVING,
            "slot7_class_plausible_at_scale": len(selected) >= MIN_SCALE_SAVING,
        },
        "scope": "One slot and one exact common-control product-factor identity. A different basis or a wider synthesis model is not ruled out.",
    }
    result_path = Path(__file__).resolve().parent / "result.json"
    receipt_path = Path(__file__).resolve().parents[2] / "evals/2026-12-31-exp372-chem-common-factor-slot7.json"
    serialized = json.dumps(output, indent=2) + "\n"
    result_path.write_text(serialized, encoding="utf-8")
    receipt_path.write_text(serialized, encoding="utf-8")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
