"""Exact formal-ANF screen for a shared monomial basis on Chemistry slot 7."""
from __future__ import annotations

from collections import Counter
from functools import cache
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import sys
import zipfile

import numpy as np


ROOT = Path(__file__).resolve().parents[4]
SLOT = 7
WIDTH_CAP = 128
SOURCE_SHA = "06e259ba9cfda30b26905149977e8ab8e0bf294247a00de488081d7c73e69e30"
SLOT_SHA = "2537d3fa0f328ba7a974719b6dddfa39368dfb485d799767e9805973118a3fbd"


def load_replay():
    sys.path.insert(0, str(ROOT / "tmp/exp210_kit/python/bltc"))
    import replay  # type: ignore[import-not-found]  # noqa: PLC0415

    return replay


def load_classifier():
    path = Path(__file__).resolve().parents[1] / "exp-296/cache_audit.py"
    spec = importlib.util.spec_from_file_location("exp296_cache_audit", path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.classify


def poly_mul(left: frozenset[int], right: frozenset[int]) -> frozenset[int]:
    """Multiply Boolean ANFs; a monomial is a bitset and x_i*x_i == x_i."""
    out: set[int] = set()
    for a in left:
        for b in right:
            monomial = a | b
            if monomial in out:
                out.remove(monomial)
            else:
                out.add(monomial)
    return frozenset(out)


def poly_xor(left: frozenset[int], right: frozenset[int]) -> frozenset[int]:
    return left ^ right


def run():
    replay = load_replay()
    classify = load_classifier()
    source_npz = ROOT / "tmp/exp258/inputs/submission.npz"
    source_zip = ROOT / "tmp/exp279/submission.zip"
    assert hashlib.sha256(source_npz.read_bytes()).hexdigest() == SOURCE_SHA
    with np.load(source_npz) as archive:
        words = np.asarray(archive["angle_words"], dtype=np.int64)

    import kickmix as km  # noqa: PLC0415

    with zipfile.ZipFile(source_zip) as archive:
        raw = archive.read(f"dfthcsos/angle_k_{SLOT}.kmb")
    assert hashlib.sha256(raw).hexdigest() == SLOT_SHA
    circuit = km.Circuit.from_file(io.BytesIO(raw), format="kmb")
    ops = replay._ops_from_text(str(circuit))
    domain = replay.Domain(nv=len(words), J=5, brot=7)
    batches = replay.table_batches(words, domain)
    replay_ok, replay_reason = replay.check_ops(ops, batches, SLOT, domain, nq=WIDTH_CAP)
    assert replay_ok, replay_reason

    actual = [0] * WIDTH_CAP
    actual[:11] = domain.daddr
    incoming = replay.incoming(batches, SLOT, domain)
    for q, value in incoming.items():
        actual[q] = value
    formal_values = domain.daddr + [incoming[q] for q in domain.wordq]
    assert len(formal_values) == 46
    symbolic = [frozenset() for _ in range(WIDTH_CAP)]
    for index in range(46):
        symbolic[index] = frozenset((1 << index,))

    @cache
    def eval_monomial(monomial: int) -> int:
        if monomial == 0:
            return domain.dmask
        bit = monomial & -monomial
        index = bit.bit_length() - 1
        if monomial == bit:
            return formal_values[index]
        return eval_monomial(monomial ^ bit) & formal_values[index]

    events: list[dict[str, int]] = []
    selected_polys: list[frozenset[int]] = []
    for index, (name, args, condition) in enumerate(ops):
        if condition is not None:
            continue
        if name == "X":
            q = args[0]
            actual[q] ^= domain.dmask
            symbolic[q] = poly_xor(symbolic[q], frozenset((0,)))
        elif name == "CX":
            a, target = args
            actual[target] ^= actual[a]
            symbolic[target] = poly_xor(symbolic[target], symbolic[a])
        elif name == "CCX":
            a, b, target = args
            value = actual[a] & actual[b]
            product = poly_mul(symbolic[a], symbolic[b])
            if classify(value, domain.nv, 3) == "high_only":
                evaluated = 0
                for monomial in product:
                    evaluated ^= eval_monomial(monomial)
                assert evaluated == value, f"ANF mismatch at operation {index}"
                events.append({"terms": len(product),
                               "degree": max((term.bit_count() for term in product), default=0)})
                selected_polys.append(product)
            actual[target] ^= value
            symbolic[target] = poly_xor(symbolic[target], product)
        elif name == "HMR":
            q = args[0]
            actual[q] = 0
            symbolic[q] = frozenset()
        else:
            assert name in ("Z", "CZ", "CCZ"), (index, name)

    assert len(events) == 143
    assert len(selected_polys) == len(events)
    occurrence_counts = Counter(monomial for poly in selected_polys for monomial in poly)
    nonlinear = {monomial for monomial in occurrence_counts if monomial.bit_count() > 1}
    degree_histogram = Counter(row["degree"] for row in events)
    term_total = sum(len(poly) for poly in selected_polys)
    parent_toffoli = int(circuit.operation_statistics().num_toffoli_like)
    nonselected_toffoli = parent_toffoli - len(events)
    basis_ccx_compute_uncompute = 2 * len(nonlinear)
    output = {
        "experiment": "exp-383-chem-slot7-shared-anf-basis",
        "status": "PASS_EXACT_ANF_SCREEN",
        "decision": "NO_GO_DIRECT_SHARED_MONOMIAL_BASIS",
        "slot": SLOT,
        "source_npz_sha256": SOURCE_SHA,
        "parent_slot_sha256": SLOT_SHA,
        "formal_input_count": 46,
        "formal_input_layout": "q0..q10 selection bits plus q11..q45 incoming word bits",
        "replay_domain": {"legal_addresses": domain.nv, "passes": 2,
                          "truth_rows": 2 * domain.nv, "parent_exact_replay": replay_ok},
        "parent": {"static_toffoli": parent_toffoli, "qubits": int(circuit.num_qubits)},
        "high_only_products": {
            "events": len(events), "distinct_formal_products": len(set(selected_polys)),
            "total_anf_terms": term_total, "maximum_terms_per_product": max(row["terms"] for row in events),
            "max_degree_histogram": dict(sorted(degree_histogram.items())),
            "unique_nonlinear_monomials": len(nonlinear),
            "nonlinear_monomial_occurrences": sum(count for m, count in occurrence_counts.items() if m.bit_count() > 1),
            "nonlinear_occurrences_after_first_use": sum(max(0, count - 1) for m, count in occurrence_counts.items()
                                                         if m.bit_count() > 1),
        },
        "direct_basis_estimate": {
            "unique_monomials_to_compute_and_uncompute": len(nonlinear),
            "ccx_compute_uncompute": basis_ccx_compute_uncompute,
            "other_parent_toffoli_left": nonselected_toffoli,
            "estimated_static_ccx": basis_ccx_compute_uncompute + nonselected_toffoli,
            "delta_vs_parent": basis_ccx_compute_uncompute + nonselected_toffoli - parent_toffoli,
            "dedicated_live_basis_wires": len(nonlinear),
            "qubits_with_dedicated_live_basis": int(circuit.num_qubits) + len(nonlinear),
            "scope": "Naive fully materialized shared monomial cache; not a lower bound on affine-product synthesis or liveness-optimized circuits.",
        },
    }
    return output


def main():
    output = run()
    root = Path(__file__).resolve().parents[2]
    serialized = json.dumps(output, indent=2) + "\n"
    (Path(__file__).resolve().parent / "result.json").write_text(serialized, encoding="utf-8")
    (root / "evals/2026-12-31-exp383-chem-slot7-shared-anf.json").write_text(serialized, encoding="utf-8")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
