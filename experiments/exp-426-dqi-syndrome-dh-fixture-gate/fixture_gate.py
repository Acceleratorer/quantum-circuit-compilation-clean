"""Classical fixture and injectivity gate for the #246 S -> (D,H) bridge.

This does not synthesize a reversible bridge or a KMB circuit.
"""
from __future__ import annotations

import importlib.util
import json
import random
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SEMANTICS_PATH = ROOT / "experiments/exp-365-dqi-halfbezout-bridge/dnh_semantics.py"
BM_MODEL_PATH = ROOT / "experiments/exp-045/bm_state_model.py"
OUTPUT = Path(__file__).resolve().with_name("result.json")
SEED = 491360
WEIGHTS = 35
POSITIONS = 4095
K = [
    3134,
    3169,
    3257,
    3302,
    3384,
    3431,
    3519,
    3552,
    3592,
    3633,
    3671,
    3727,
    3792,
    3854,
    3921,
    3977,
    4054,
]


SPEC = importlib.util.spec_from_file_location("exp365_dnh", SEMANTICS_PATH)
assert SPEC and SPEC.loader
dnh = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(dnh)
BM_SPEC = importlib.util.spec_from_file_location("exp045_bm_model", BM_MODEL_PATH)
assert BM_SPEC and BM_SPEC.loader
bm_model = importlib.util.module_from_spec(BM_SPEC)
sys.modules[BM_SPEC.name] = bm_model
BM_SPEC.loader.exec_module(bm_model)
BM_FIELD = bm_model.GF2Field(12, 0x1053)


def trim(values: list[int]) -> list[int]:
    while values and values[-1] == 0:
        values.pop()
    return values


def add(left: list[int], right: list[int]) -> list[int]:
    out = [0] * max(len(left), len(right))
    for i, value in enumerate(left):
        out[i] ^= value
    for i, value in enumerate(right):
        out[i] ^= value
    return trim(out)


def pad(values: list[int], size: int) -> list[int]:
    if len(values) > size:
        raise ValueError("polynomial exceeds the fixed coefficient width")
    return values[:] + [0] * (size - len(values))


def eval_poly(poly: list[int], x: int) -> int:
    value = 0
    for coefficient in reversed(poly):
        value = dnh.gf_mul(value, x) ^ coefficient
    return value


def derivative(poly: list[int]) -> list[int]:
    out = [0] * max(0, len(poly) - 1)
    for degree in range(1, len(poly), 2):
        out[degree - 1] = poly[degree]
    return trim(out)


def field_powers() -> list[int]:
    values = [1]
    for _ in range(1, POSITIONS):
        values.append(dnh.gf_mul(values[-1], 2))
    assert dnh.gf_mul(values[-1], 2) == 1
    assert len(set(values)) == POSITIONS
    return values


def moments(error: dict[int, int], powers: list[int]) -> list[int]:
    out = [0] * 70
    for position, coefficient in error.items():
        value = dnh.gf_mul(coefficient, powers[position])
        for index in range(70):
            out[index] ^= value
            value = dnh.gf_mul(value, powers[position])
    return out


def fixtures(powers: list[int]) -> list[tuple[str, int, dict[int, int], list[int]]]:
    rng = random.Random(SEED)
    out: list[tuple[str, int, dict[int, int], list[int]]] = []

    for weight in range(36):
        for _ in range(4):
            positions = rng.sample(range(POSITIONS), weight)
            error = {position: rng.randrange(1, 4096) for position in positions}
            out.append(("random", weight, error, moments(error, powers)))

        if weight:
            positions = rng.sample(range(POSITIONS), weight)
            locator = [1]
            for position in positions:
                locator = dnh.pmul(locator, [powers[position], 1])
            locator_derivative = derivative(locator)
            error = {
                position: dnh.gf_inv(
                    dnh.gf_mul(powers[position], eval_poly(locator_derivative, powers[position]))
                )
                for position in positions
            }
            out.append(("constant_numerator", weight, error, moments(error, powers)))

    all_pole_poly = [1]
    for root in K:
        all_pole_poly = dnh.pmul(all_pole_poly, [root, 1, 1])
    for _ in range(24):
        positions = rng.sample(range(POSITIONS), 35)
        locator = [1]
        for position in positions:
            locator = dnh.pmul(locator, [powers[position], 1])
        locator_derivative = derivative(locator)
        numerator_scale = rng.randrange(1, 4096)
        error = {
            position: dnh.gf_mul(
                numerator_scale,
                dnh.gf_inv(
                    dnh.gf_mul(
                        dnh.gf_mul(powers[position], eval_poly(all_pole_poly, powers[position])),
                        eval_poly(locator_derivative, powers[position]),
                    )
                ),
            )
            for position in positions
        }
        out.append(("all_pole", 35, error, moments(error, powers)))
    return out


def berlekamp_massey(sequence: list[int]) -> tuple[list[int], int]:
    """Return the standard BM connection polynomial and final complexity."""
    c, backup = [1], [1]
    complexity, shift, last_discrepancy = 0, 1, 1
    for index, sample in enumerate(sequence):
        discrepancy = sample
        for offset in range(1, min(complexity + 1, len(c))):
            discrepancy ^= dnh.gf_mul(c[offset], sequence[index - offset])
        if not discrepancy:
            shift += 1
            continue

        old_c = c[:]
        factor = dnh.gf_mul(discrepancy, dnh.gf_inv(last_discrepancy))
        for offset, coefficient in enumerate(backup):
            if not coefficient:
                continue
            target = offset + shift
            if target >= len(c):
                c.extend([0] * (target + 1 - len(c)))
            c[target] ^= dnh.gf_mul(factor, coefficient)
        trim(c)

        if 2 * complexity <= index:
            complexity = index + 1 - complexity
            backup, last_discrepancy, shift = old_c, discrepancy, 1
        else:
            shift += 1
    return c, complexity


def decode_dn(sequence: list[int]) -> tuple[list[int], list[int], int]:
    connection, complexity = berlekamp_massey(sequence)
    model_state = bm_model.bm_prefix_states(sequence, BM_FIELD)[-1]
    if [1] + list(model_state.c_coefficients) != connection or model_state.linear_complexity != complexity:
        raise AssertionError("local BM recurrence disagrees with the independent Exp-045 state model")
    product = dnh.pmul(sequence, connection)
    numerator = trim(pad(product[:complexity], complexity)[::-1])
    if any(product[complexity:70]):
        raise AssertionError("BM residual is nonzero above the locator degree")
    return connection[::-1], numerator, complexity


def squarefree_pad(locator: list[int], numerator: list[int], weight: int) -> tuple[list[int], list[int]]:
    padding = [0, 1] if (35 - weight) % 2 else [1]
    for root in K[: (35 - weight) // 2]:
        padding = dnh.pmul(padding, [root, 1, 1])
    padded_locator = trim(dnh.pmul(locator, padding))
    padded_numerator = trim(dnh.pmul(numerator, padding)) if numerator else []
    if len(padded_locator) != 36 or padded_locator[-1] != 1:
        raise AssertionError("squarefree padding did not produce a monic degree-35 locator")
    return padded_locator, padded_numerator


def half_reference(locator: list[int], numerator: list[int]) -> list[int]:
    """Independent orchestration of the #246 half-coordinate definition."""
    a = trim([dnh.gf_pow(value, 1 << 11) for value in locator[0::2]])
    b = trim([dnh.gf_pow(value, 1 << 11) for value in locator[1::2]])
    n0 = trim([dnh.gf_pow(value, 1 << 11) for value in numerator[0::2]])
    n1 = trim([dnh.gf_pow(value, 1 << 11) for value in numerator[1::2]])
    if len(b) != 18 or b[-1] != 1:
        raise AssertionError("padded locator has the wrong half-degree shape")

    inverse_a = dnh.pinvmod(a, b)
    u = dnh.pdivrem(dnh.pmul(n0, inverse_a), b)[1]
    t = dnh.pdivrem(dnh.pmul(n1, inverse_a), b)[1]
    z, z_rem = dnh.pdivrem(add(n0, dnh.pmul(a, u)), b)
    w, w_rem = dnh.pdivrem(add(n1, dnh.pmul(a, t)), b)
    if z_rem or w_rem:
        raise AssertionError("numerator decomposition has nonzero quotient remainder")
    v0 = add(z, [0] + t)
    v1 = add(w, u)
    values = [0] * 35
    for index, value in enumerate(v0):
        values[2 * index] = dnh.gf_mul(value, value)
    for index, value in enumerate(v1):
        values[2 * index + 1] = dnh.gf_mul(value, value)

    q0 = n0[17] if len(n0) > 17 else 0
    return [q0] + pad(t, 17) + pad(u, 17)


def high_degree_counterexample() -> dict[str, object]:
    sequence = [0] * 69 + [1]
    _, complexity = berlekamp_massey(sequence)
    model_complexity = bm_model.bm_prefix_states(sequence, BM_FIELD)[-1].linear_complexity
    if model_complexity != complexity:
        raise AssertionError("high-degree counterexample disagrees with the Exp-045 BM model")
    if complexity <= 35:
        raise AssertionError("expected the late impulse to exceed the #246 degree-35 domain")
    return {
        "sequence": "S0..S68=0, S69=1",
        "linear_complexity": complexity,
        "supported_by_degree35_reference": False,
    }


def run() -> dict[str, object]:
    powers = field_powers()
    rows = fixtures(powers)
    if len(rows) != 203:
        raise AssertionError(f"expected 203 fixtures, got {len(rows)}")

    groups: dict[str, int] = {}
    input_to_fixture: dict[tuple[int, ...], str] = {}
    input_to_output: dict[tuple[int, ...], tuple[int, ...]] = {}
    output_to_input: dict[tuple[int, ...], tuple[int, ...]] = {}
    output_collisions: list[dict[str, object]] = []
    duplicate_input_fixtures = 0
    max_complexity = 0
    semantic_roundtrips = 0

    for index, (label, weight, error, syndrome) in enumerate(rows):
        groups[label] = groups.get(label, 0) + 1
        connection_locator, numerator, complexity = decode_dn(syndrome)
        max_complexity = max(max_complexity, complexity)
        if complexity != weight:
            raise AssertionError(f"fixture {index} ({label}, w={weight}) has BM complexity {complexity}")

        locator, padded_numerator = squarefree_pad(connection_locator, numerator, weight)
        numerator_words = pad(padded_numerator, 35)
        reference_h = half_reference(locator, numerator_words)
        mapped_h, is_valid = dnh.forward(locator, numerator_words)
        if not is_valid or mapped_h != reference_h:
            raise AssertionError(f"Exp-365 map disagrees on fixture {index} ({label}, w={weight})")
        restored_numerator, inverse_valid = dnh.inverse(locator, mapped_h)
        if not inverse_valid or restored_numerator != numerator_words:
            raise AssertionError(f"Exp-365 inverse failed on fixture {index} ({label}, w={weight})")
        semantic_roundtrips += 1

        syndrome_key = tuple(syndrome)
        packed_dh = tuple(locator[:-1] + reference_h)
        previous_label = input_to_fixture.get(syndrome_key)
        current_label = f"{label}:{weight}:{index}"
        if previous_label is None:
            input_to_fixture[syndrome_key] = current_label
        else:
            duplicate_input_fixtures += 1
            if input_to_output[syndrome_key] != packed_dh:
                raise AssertionError(f"same syndrome mapped to different outputs: {previous_label} and {current_label}")
        input_to_output[syndrome_key] = packed_dh
        previous_input = output_to_input.get(packed_dh)
        if previous_input is not None and previous_input != syndrome_key:
            output_collisions.append(
                {"fixture": current_label, "collides_with": input_to_fixture[previous_input]}
            )
        else:
            output_to_input[packed_dh] = syndrome_key

    counterexample = high_degree_counterexample()
    input_unique = len(input_to_fixture)
    output_unique = len(output_to_input)
    injective = not output_collisions and input_unique == output_unique
    return {
        "experiment": "exp-426",
        "status": "PASS_CLASSICAL_FIXTURES_INJECTIVE_NATIVE_BRIDGE_NOT_BUILT" if injective else "STOP_OUTPUT_COLLISION",
        "scope": "203 supported syndrome fixtures and classical D,N <-> D,H semantics; no KMB bridge",
        "source_pins": {
            "pr246": "f88814465d71ec05d9585efb78a7da1aca560e8d",
            "local_exp365_semantics": "experiments/exp-365-dqi-halfbezout-bridge/dnh_semantics.py",
            "local_bm_model_crosscheck": "experiments/exp-045/bm_state_model.py",
        },
        "field": {"degree": 12, "modulus": hex(dnh.MOD), "primitive_element": 2},
        "fixture_counts": {"total": len(rows), "groups": groups, "weights": list(range(36))},
        "checks": {
            "canonical_locator_and_half_frame_match_reference": True,
            "exp365_forward_matches_reference": True,
            "exp365_inverse_roundtrips_dn": semantic_roundtrips == len(rows),
            "duplicate_syndrome_fixtures_consistent": duplicate_input_fixtures == len(rows) - input_unique,
            "packed_dh_outputs_injective_on_fixture_set": injective,
        },
        "injectivity": {
            "duplicate_input_fixtures": duplicate_input_fixtures,
            "unique_syndromes": input_unique,
            "unique_packed_dh_outputs": output_unique,
            "collision_count": len(output_collisions),
            "collisions": output_collisions,
        },
        "bm_complexity": {"maximum_supported_fixture": max_complexity},
        "out_of_domain_counterexample": counterexample,
        "native_bridge": {
            "status": "NOT_BUILT",
            "f_then_inverse_roundtrip": False,
            "scratch_cleanup": False,
            "blocker": "No reversible 70-symbol syndrome-to-D,N/BM update or in-place D,H packing circuit exists; Exp-367 only builds a two-symbol prefix at Q=911, above the 900-qubit cap.",
            "workspace_cap_qubits": 60,
            "gate_cost": None,
        },
    }


if __name__ == "__main__":
    result = run()
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
