"""Exact linear-span lower bound for slot-7 high-only product sharing."""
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


ROOT = Path(__file__).resolve().parents[4]
SLOT = 7
WIDTH_CAP = 128
SOURCE_SHA = "06e259ba9cfda30b26905149977e8ab8e0bf294247a00de488081d7c73e69e30"
SLOT_SHA = "2537d3fa0f328ba7a974719b6dddfa39368dfb485d799767e9805973118a3fbd"


def load_context():
    sys.path.insert(0, str(ROOT / "tmp/exp210_kit/python/bltc"))
    import replay  # type: ignore[import-not-found]  # noqa: PLC0415

    classifier_path = Path(__file__).resolve().parents[1] / "exp-296/cache_audit.py"
    spec = importlib.util.spec_from_file_location("exp296_cache_audit", classifier_path)
    assert spec and spec.loader
    classifier = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(classifier)

    import kickmix as km  # noqa: PLC0415

    source_npz = ROOT / "tmp/exp258/inputs/submission.npz"
    source_zip = ROOT / "tmp/exp279/submission.zip"
    assert hashlib.sha256(source_npz.read_bytes()).hexdigest() == SOURCE_SHA
    with np.load(source_npz) as archive:
        words = np.asarray(archive["angle_words"], dtype=np.int64)
    with zipfile.ZipFile(source_zip) as archive:
        raw = archive.read(f"dfthcsos/angle_k_{SLOT}.kmb")
    assert hashlib.sha256(raw).hexdigest() == SLOT_SHA
    circuit = km.Circuit.from_file(io.BytesIO(raw), format="kmb")
    ops = replay._ops_from_text(str(circuit))
    domain = replay.Domain(nv=len(words), J=5, brot=7)
    batches = replay.table_batches(words, domain)
    replay_ok, replay_reason = replay.check_ops(ops, batches, SLOT, domain, nq=WIDTH_CAP)
    assert replay_ok, replay_reason
    return replay, classifier.classify, circuit, ops, domain, batches, words


def poly_mul(left: frozenset[int], right: frozenset[int]) -> frozenset[int]:
    out: set[int] = set()
    for a in left:
        for b in right:
            m = a | b  # Boolean idempotence: x_i * x_i == x_i.
            if m in out:
                out.remove(m)
            else:
                out.add(m)
    return frozenset(out)


def nonlinear_vector_rank(polys: list[frozenset[int]]) -> tuple[int, int, int]:
    """Rank modulo affine functions, and count independent/redundant outputs."""
    monomials = sorted({m for poly in polys for m in poly if m.bit_count() > 1})
    index = {m: i for i, m in enumerate(monomials)}
    pivots: dict[int, int] = {}
    redundant = 0
    for poly in polys:
        row = 0
        for monomial in poly:
            if monomial.bit_count() > 1:
                row ^= 1 << index[monomial]
        while row:
            pivot = row.bit_length() - 1
            if pivot in pivots:
                row ^= pivots[pivot]
            else:
                pivots[pivot] = row
                break
        if not row:
            redundant += 1
    return len(pivots), len(monomials), redundant


def function_basis(values: list[int]) -> dict[int, int]:
    basis: dict[int, int] = {}
    for value in values:
        row = value
        while row:
            pivot = row.bit_length() - 1
            if pivot in basis:
                row ^= basis[pivot]
            else:
                basis[pivot] = row
                break
    return basis


def in_span(value: int, basis: dict[int, int]) -> bool:
    row = value
    while row:
        pivot = row.bit_length() - 1
        if pivot not in basis:
            return False
        row ^= basis[pivot]
    return True


def run():
    replay, classify, circuit, ops, domain, batches, words = load_context()
    actual = [0] * WIDTH_CAP
    actual[:11] = domain.daddr
    incoming = replay.incoming(batches, SLOT, domain)
    for q, value in incoming.items():
        actual[q] = value

    symbolic = [frozenset() for _ in range(WIDTH_CAP)]
    for index in range(46):
        symbolic[index] = frozenset((1 << index,))

    high_products: list[frozenset[int]] = []
    high_values: list[int] = []
    high_degrees = Counter()
    ccx_products: list[frozenset[int]] = []
    ccx_values: list[int] = []
    for index, (name, args, condition) in enumerate(ops):
        if condition is not None:
            continue
        if name == "X":
            q = args[0]
            actual[q] ^= domain.dmask
            symbolic[q] ^= frozenset((0,))
        elif name == "CX":
            a, target = args
            actual[target] ^= actual[a]
            symbolic[target] ^= symbolic[a]
        elif name == "CCX":
            a, b, target = args
            value = actual[a] & actual[b]
            product = poly_mul(symbolic[a], symbolic[b])
            ccx_products.append(product)
            ccx_values.append(value)
            if classify(value, domain.nv, 3) == "high_only":
                evaluated = 0
                for monomial in product:
                    if monomial == 0:
                        term = domain.dmask
                    else:
                        term = domain.dmask
                        bits = monomial
                        while bits:
                            bit = bits & -bits
                            term &= (domain.daddr + [incoming[q] for q in domain.wordq])[bit.bit_length() - 1]
                            bits ^= bit
                    evaluated ^= term
                assert evaluated == value, f"ANF mismatch at CCX op {index}"
                high_products.append(product)
                high_values.append(value)
                high_degrees[max((m.bit_count() for m in product), default=0)] += 1
            actual[target] ^= value
            symbolic[target] ^= product
        elif name == "HMR":
            q = args[0]
            actual[q] = 0
            symbolic[q] = frozenset()
        else:
            assert name in ("Z", "CZ", "CCZ"), (index, name)

    assert len(high_products) == 143
    rank, nonlinear_monomials, dependent = nonlinear_vector_rank(high_products)
    all_rank, all_monomials, all_dependent = nonlinear_vector_rank(ccx_products)
    input_functions = domain.daddr + [incoming[q] for q in domain.wordq]
    affine_functions = [domain.dmask, *input_functions]
    affine_basis = function_basis(affine_functions)
    high_domain_rank = len(function_basis([*affine_functions, *high_values])) - len(affine_basis)
    all_domain_rank = len(function_basis([*affine_functions, *ccx_values])) - len(affine_basis)
    pair_products = [input_functions[i] & input_functions[j]
                     for i in range(len(input_functions)) for j in range(i + 1, len(input_functions))]
    one_layer_affine_product_basis = function_basis([*affine_functions, *pair_products])
    one_layer_representable = sum(in_span(value, one_layer_affine_product_basis) for value in high_values)
    parent_toffoli = int(circuit.operation_statistics().num_toffoli_like)
    output = {
        "experiment": "exp-385-chem-slot7-affine-basis",
        "status": "PASS_EXACT_FUNCTION_RANK_SCREEN",
        "decision": "NO_GO_LOW_RANK_LINEAR_SHARING_OF_CURRENT_PRODUCTS",
        "slot": SLOT,
        "source_npz_sha256": SOURCE_SHA,
        "parent_slot_sha256": SLOT_SHA,
        "replay_domain": {"legal_addresses": domain.nv, "passes": 2,
                          "truth_rows": 2 * domain.nv, "parent_exact_replay": True},
        "parent": {"static_toffoli": parent_toffoli, "qubits": int(circuit.num_qubits)},
        "high_only": {
            "product_count": len(high_products),
            "nonlinear_monomial_columns": nonlinear_monomials,
            "exact_rank_modulo_affine_functions": rank,
            "linearly_dependent_products": dependent,
            "rank_basis_ccx_floor_if_replaced_only_by_cx_combinations": rank,
            "replay_domain_rank_modulo_affine_inputs": high_domain_rank,
            "one_layer_affine_product_representable_count": one_layer_representable,
            "max_degree_histogram": dict(sorted(high_degrees.items())),
        },
        "all_ccx_products": {
            "product_count": len(ccx_products),
            "nonlinear_monomial_columns": all_monomials,
            "exact_rank_modulo_affine_functions": all_rank,
            "linearly_dependent_products": all_dependent,
            "replay_domain_rank_modulo_affine_inputs": all_domain_rank,
            "scope": "Rank of the existing CCX product functions only; this does not lower-bound arbitrary redesigned circuits or phase-gate synthesis.",
        },
        "scale_gate": {
            "current_high_only_ccx": 143,
            "minimum_saving_needed_for_chemistry_scale": 67,
            "required_replacement_basis_size": 76,
            "current_product_linear_basis_minimum_ccx": all_domain_rank,
            "max_saving_in_current_product_linear_basis_model": parent_toffoli - all_domain_rank,
            "current_product_linear_basis_can_clear_gate": parent_toffoli - all_domain_rank >= 67,
        },
        "scope": "Exact function-space screen. It tests replacing current product functions by a smaller basis plus CNOT/linear recombination; it does not search cascaded products or a new affine-product circuit.",
    }
    return output


def main():
    output = run()
    experiment_dir = Path(__file__).resolve().parent
    serialized = json.dumps(output, indent=2) + "\n"
    (experiment_dir / "result.json").write_text(serialized, encoding="utf-8")
    (experiment_dir / "eval_receipt.json").write_text(serialized, encoding="utf-8")
    (Path(__file__).resolve().parents[2] / "evals/2026-12-31-exp385-chem-slot7-affine-basis.json").write_text(
        serialized, encoding="utf-8"
    )
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
