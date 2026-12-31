"""Exact full-domain screen for reusing staged high-only Chemistry products.

The input circuit and table are read from the workspace's pinned exp-279 and
exp-258 artifacts. Nothing outside this experiment directory is written.
"""
from __future__ import annotations

from collections import defaultdict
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
PARENT_SLOT_SHA = "2537d3fa0f328ba7a974719b6dddfa39368dfb485d799767e9805973118a3fbd"
SLOT = 7
WIDTH_CAP = 128
MIN_SCALE_SAVING = 67


def load_replay():
    replay_root = WORKSPACE / "tmp/exp210_kit/python/bltc"
    sys.path.insert(0, str(replay_root))
    import replay  # type: ignore[import-not-found]  # noqa: PLC0415

    return replay


def load_classifier():
    path = Path(__file__).resolve().parents[1] / "exp-296/cache_audit.py"
    spec = importlib.util.spec_from_file_location("exp296_cache_audit", path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.classify


def text_op(op):
    name, args, condition = op
    text = name + " " + " ".join(f"q{a}" if isinstance(a, int) else str(a) for a in args)
    return text + (" if " + condition if condition is not None else "")


def build_circuit(km, original_text: str, ops):
    header = [line for line in original_text.splitlines() if line.startswith(("APPEND_TO_REGISTER", "REGISTER"))]
    return km.Circuit("\n".join(header + [text_op(op) for op in ops]) + "\n")


def simulate_and_screen(ops, replay, domain, classify, words):
    state = [0] * WIDTH_CAP
    state[:11] = domain.daddr
    batches = replay.table_batches(words, domain)
    for q, value in replay.incoming(batches, SLOT, domain).items():
        state[q] = value

    high_events = []
    visible_reuse = 0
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
            kind = classify(product, domain.nv, 3)
            if kind == "high_only":
                sources = [q for q, value in enumerate(state) if q != target and value == product]
                high_events.append({"index": index, "a": a, "b": b, "target": target, "product": product,
                                    "currently_live_sources": sources})
                if sources:
                    visible_reuse += 1
            state[target] ^= product
        elif name == "HMR":
            state[args[0]] = 0
        else:
            assert name in ("Z", "CZ", "CCZ"), name

    groups = defaultdict(list)
    for event in high_events:
        groups[event["product"]].append(event)
    repeated = [events for events in groups.values() if len(events) > 1]
    repeat_savings_upper_bound = sum(len(events) - 1 for events in repeated)
    return {
        "high_only_events": len(high_events),
        "distinct_high_only_functions": len(groups),
        "repeated_function_groups": len(repeated),
        "events_in_repeated_groups": sum(len(events) for events in repeated),
        "ideal_ccx_savings_upper_bound": repeat_savings_upper_bound,
        "currently_live_reuse_events": visible_reuse,
        "groups": repeated,
    }


def live_reuse_candidate(ops, replay, domain, classify, words):
    """Replace a high-only CCX with CX only when an exact live product exists."""
    state = [0] * WIDTH_CAP
    state[:11] = domain.daddr
    batches = replay.table_batches(words, domain)
    for q, value in replay.incoming(batches, SLOT, domain).items():
        state[q] = value

    changed = list(ops)
    saved = 0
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
                source = next((q for q, value in enumerate(state) if q != target and value == product), None)
                if source is not None:
                    changed[index] = ("CX", [source, target], None)
                    state[target] ^= state[source]
                    saved += 1
                    continue
            state[target] ^= product
        elif name == "HMR":
            state[args[0]] = 0
        else:
            assert name in ("Z", "CZ", "CCZ"), name
    ok, why = replay.check_ops(changed, batches, SLOT, domain, nq=WIDTH_CAP)
    return changed, saved, ok, why


def main():
    replay = load_replay()
    classify = load_classifier()
    source_npz = WORKSPACE / "tmp/exp258/inputs/submission.npz"
    source_zip = WORKSPACE / "tmp/exp279/submission.zip"
    source_summary = WORKSPACE / "tmp/exp296/summary.json"
    assert hashlib.sha256(source_npz.read_bytes()).hexdigest() == SOURCE_SHA
    with np.load(source_npz) as data:
        words = np.asarray(data["angle_words"], dtype=np.int64)
    prior = json.loads(source_summary.read_text(encoding="utf-8"))
    prior_slot = next(row for row in prior["slots"] if row["slot"] == SLOT)
    assert prior_slot["circuit_sha256"] == PARENT_SLOT_SHA

    import kickmix as km  # noqa: PLC0415

    with zipfile.ZipFile(source_zip) as archive:
        raw = archive.read(f"dfthcsos/angle_k_{SLOT}.kmb")
    assert hashlib.sha256(raw).hexdigest() == PARENT_SLOT_SHA
    circuit = km.Circuit.from_file(io.BytesIO(raw), format="kmb")
    original_text = str(circuit)
    ops = replay._ops_from_text(original_text)
    domain = replay.Domain(nv=len(words), J=5, brot=7)
    batches = replay.table_batches(words, domain)
    base_ok, base_reason = replay.check_ops(ops, batches, SLOT, domain, nq=WIDTH_CAP)
    assert base_ok, base_reason

    screen = simulate_and_screen(ops, replay, domain, classify, words)
    candidate_ops, live_saved, candidate_ok, candidate_reason = live_reuse_candidate(
        ops, replay, domain, classify, words
    )
    candidate = build_circuit(km, original_text, candidate_ops)
    base_toffoli = int(circuit.operation_statistics().num_toffoli_like)
    candidate_toffoli = int(candidate.operation_statistics().num_toffoli_like)
    base_qubits = int(circuit.num_qubits)
    candidate_qubits = int(candidate.num_qubits)
    assert candidate_ok, candidate_reason
    assert candidate_toffoli == base_toffoli - live_saved
    assert candidate_qubits <= WIDTH_CAP

    output = {
        "experiment": "exp-368",
        "status": "complete",
        "decision": "NO_GO_EXACT_HIGH_FUNCTION_REUSE",
        "slot": SLOT,
        "source_npz_sha256": SOURCE_SHA,
        "parent_slot_sha256": PARENT_SLOT_SHA,
        "parent": {"static_toffoli": base_toffoli, "qubits": base_qubits, "exact_replay": base_ok},
        "screen": {k: v for k, v in screen.items() if k != "groups"},
        "live_reuse_candidate": {
            "method": "Replace high-only CCX only when an identical full-domain function is already live as a wire",
            "reused_events": live_saved,
            "static_toffoli": candidate_toffoli,
            "qubits": candidate_qubits,
            "gate_count_measurement_kind": "KickMix operation_statistics().num_toffoli_like; static CCX/CCZ count",
            "exact_forward_reverse_phase_scratch_replay": candidate_ok,
            "replay_reason": candidate_reason,
            "saving": base_toffoli - candidate_toffoli,
            "candidate_kmb_emitted": candidate_toffoli < base_toffoli,
        },
        "scale_gate": {
            "chemistry_only_cost_gate": 166834426,
            "incumbent_chemistry_cost": 242895129.49325058,
            "required_fractional_reduction": 1 - 166834426 / 242895129.49325058,
            "incumbent_total_static_toffoli_sum": 3188,
            "ideal_saved_ccx_needed_across_15_slots": 3188 * (1 - 166834426 / 242895129.49325058),
            "ideal_average_saved_ccx_per_slot": 3188 * (1 - 166834426 / 242895129.49325058) / 15,
            "slot7_scale_plausible": (base_toffoli - candidate_toffoli) >= MIN_SCALE_SAVING,
            "per_slot_threshold": MIN_SCALE_SAVING,
            "ideal_cache_ceiling_can_reach_threshold": screen["ideal_ccx_savings_upper_bound"] >= MIN_SCALE_SAVING,
        },
        "scope": "One W82 slot only. The zero-savings bound covers memoizing identical existing high-only Boolean products; it does not cover a different product basis or factorization.",
    }
    result = Path(__file__).resolve().parent / "result.json"
    receipt = Path(__file__).resolve().parents[2] / "evals/2026-12-31-exp368-chem-slot7-staged-cache.json"
    serialized = json.dumps(output, indent=2) + "\n"
    result.write_text(serialized, encoding="utf-8")
    receipt.write_text(serialized, encoding="utf-8")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
