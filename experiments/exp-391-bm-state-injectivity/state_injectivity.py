"""Check and invert the full BM state after four field symbols."""
from __future__ import annotations

import importlib.util
import itertools
import json
import random
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
BM_MODEL = ROOT / "experiments/exp-045/bm_state_model.py"
OUT = Path(__file__).resolve().parent
RECEIPT = OUT / "result.json"

SPEC = importlib.util.spec_from_file_location("exp045_bm_state_model", BM_MODEL)
assert SPEC and SPEC.loader
bm = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = bm
SPEC.loader.exec_module(bm)


def coefficient(values: tuple[int, ...], index: int) -> int:
    """Return C[index], with absent trailing coefficients interpreted as 0."""
    return values[index - 1] if index <= len(values) else 0


def backup_coefficient(values: tuple[int, ...], index: int) -> int:
    return values[index - 1] if index <= len(values) else 0


def inverse_four(state, field) -> tuple[int, int, int, int]:
    """Recover S0..S3 from the full fixed-time BM state after four steps.

    Branches follow the last nonzero discrepancy/linear-complexity update.
    All divisions are by a nonzero discrepancy or coefficient guaranteed by
    that branch.
    """
    c1 = coefficient(state.c_coefficients, 1)
    c2 = coefficient(state.c_coefficients, 2)
    c3 = coefficient(state.c_coefficients, 3)
    c4 = coefficient(state.c_coefficients, 4)
    r = backup_coefficient(state.backup_coefficients, 1)
    b = state.last_discrepancy

    if state.linear_complexity == 0 and state.shift == 5:
        return 0, 0, 0, 0

    if state.linear_complexity == 4 and state.shift == 1:
        assert c4 != 0
        return 0, 0, 0, c4

    if state.linear_complexity == 3 and state.shift == 2:
        assert c3 != 0
        s2 = c3
        s3 = field.mul(c1, s2)
        return 0, 0, s2, s3

    if state.linear_complexity == 2 and state.shift == 3:
        s1 = b
        assert s1 != 0
        s2 = field.mul(c1, s1)
        d3 = field.mul(s1, c2 ^ s1)
        s3 = d3 ^ field.mul(c1, s2) ^ field.mul(s1, s1)
        return 0, s1, s2, s3

    if state.linear_complexity == 1 and state.shift == 4:
        s0 = b
        assert s0 != 0
        s1 = field.mul(c1, s0)
        s2 = field.mul(c1, s1)
        s3 = field.mul(c1, s2)
        return s0, s1, s2, s3

    if state.linear_complexity == 3 and state.shift == 1:
        # Last complexity increase happened on S3; B is the prior C=(1,r).
        d3 = b
        assert d3 != 0 and c3 != 0
        s0 = field.mul(d3, field.inv(c3))
        s1 = field.mul(r, s0)
        s2 = field.mul(r, s1)
        s3 = d3 ^ field.mul(r, s2)
        return s0, s1, s2, s3

    if state.linear_complexity == 2 and state.shift == 2:
        # Last complexity increase happened on S2; the S3 update is no-L.
        d2 = b
        alpha = c1 ^ r
        e = c2 ^ field.mul(alpha, r)
        assert d2 != 0 and e != 0
        s0 = field.mul(d2, field.inv(e))
        s1 = field.mul(r, s0)
        s2 = d2 ^ field.mul(r, s1)
        d3 = field.mul(alpha, d2)
        s3 = d3 ^ field.mul(r, s2) ^ field.mul(e, s1)
        return s0, s1, s2, s3

    raise ValueError(
        "unrecognized four-step BM state branch: "
        f"L={state.linear_complexity}, shift={state.shift}, state={state.key()}"
    )


def screen(field, prefixes: list[tuple[int, int, int, int]]) -> dict[str, object]:
    first_for_state: dict[tuple[object, ...], tuple[int, int, int, int]] = {}
    collisions: list[dict[str, object]] = []
    inverse_checks = 0

    for prefix in prefixes:
        state = bm.bm_prefix_states(prefix, field)[-1]
        recovered = inverse_four(state, field)
        if recovered != prefix:
            raise AssertionError({"prefix": prefix, "recovered": recovered, "state": state.key()})
        inverse_checks += 1
        prior = first_for_state.get(state.key())
        if prior is not None and prior != prefix:
            collisions.append({"prefix_a": prior, "prefix_b": prefix, "state": state.key()})
        else:
            first_for_state[state.key()] = prefix

    return {
        "prefixes": len(prefixes),
        "unique_full_states": len(first_for_state),
        "collision_count": len(collisions),
        "sample_collision": collisions[0] if collisions else None,
        "algebraic_inverse_matches_every_prefix": inverse_checks == len(prefixes),
    }


def main() -> None:
    gf2 = bm.GF2Field(1, 0b11)
    gf4 = bm.GF2Field(2, 0b111)
    gf8 = bm.GF2Field(3, 0b1011)
    gf16 = bm.GF2Field(4, 0b10011)
    small_fields = {
        "GF(2)": screen(gf2, list(itertools.product(range(gf2.order), repeat=4))),
        "GF(4)": screen(gf4, list(itertools.product(range(gf4.order), repeat=4))),
        "GF(8)": screen(gf8, list(itertools.product(range(gf8.order), repeat=4))),
        "GF(16)": screen(gf16, list(itertools.product(range(gf16.order), repeat=4))),
    }
    gf4_prefixes = list(itertools.product(range(gf4.order), repeat=4))
    gf4_result = screen(gf4, gf4_prefixes)

    gf2_12 = bm.GF2Field(12, 0x1053)
    rng = random.Random(3912026)
    gf2_12_prefixes = [
        (0, 0, 0, 0),
        (0, 0, 0, 1),
        (0, 0, 1, 0),
        (0, 1, 0, 0),
        (1, 0, 1, 1),
        (1, 0, 1, 0),
        (1, 1, 0, 1),
        (4095, 0, 0, 1),
        (4095, 4095, 4095, 4095),
    ]
    gf2_12_prefixes.extend(
        tuple(rng.randrange(gf2_12.order) for _ in range(4)) for _ in range(65_536)
    )
    gf2_12_result = screen(gf2_12, gf2_12_prefixes)

    branch_witnesses = {
        "L0_shift5": (0, 0, 0, 0),
        "L4_shift1": (0, 0, 0, 1),
        "L3_shift2": (0, 0, 1, 0),
        "L2_shift3": (0, 1, 0, 0),
        "L1_shift4": (1, 1, 1, 1),
        "L3_shift1": (1, 0, 0, 1),
        "L2_shift2": (1, 1, 0, 1),
    }
    explicit_branch_checks = {}
    for label, prefix in branch_witnesses.items():
        state = bm.bm_prefix_states(prefix, gf2_12)[-1]
        recovered = inverse_four(state, gf2_12)
        assert recovered == prefix
        explicit_branch_checks[label] = {
            "prefix": list(prefix),
            "actual_L_shift": [state.linear_complexity, state.shift],
            "inverse_matches": recovered == prefix,
            "backup_coefficients": list(state.backup_coefficients),
        }
    expected_branch_pairs = {
        "L0_shift5": [0, 5],
        "L4_shift1": [4, 1],
        "L3_shift2": [3, 2],
        "L2_shift3": [2, 3],
        "L1_shift4": [1, 4],
        "L3_shift1": [3, 1],
        "L2_shift2": [2, 2],
    }
    for label, expected in expected_branch_pairs.items():
        assert explicit_branch_checks[label]["actual_L_shift"] == expected

    parent_check_prefix = (1, 0, 1, 0)
    parent_check_state = bm.bm_prefix_states(parent_check_prefix, gf2_12)[-1]
    parent_check_recovered = inverse_four(parent_check_state, gf2_12)
    assert (parent_check_state.linear_complexity, parent_check_state.shift) == (2, 2)
    assert parent_check_recovered == parent_check_prefix

    receipt = {
        "experiment": "exp-391",
        "status": "ALGEBRAIC_INVERSE_FOUND",
        "scope": "full BM continuation state after four symbols; no native circuit or full DQI build",
        "field": "GF(2^m), characteristic 2; GF(2^12) check uses polynomial modulus 0x1053",
        "small_fields_exhaustive": small_fields,
        "small_field_total_prefixes": sum(result["prefixes"] for result in small_fields.values()),
        "gf4_exhaustive": gf4_result,
        "gf2_12_deterministic_screen": {
            **gf2_12_result,
            "seed": 3912026,
            "random_prefixes": 65_536,
            "total_prefixes_including_boundary_cases": len(gf2_12_prefixes),
        },
        "explicit_branch_checks": explicit_branch_checks,
        "additional_parent_check": {
            "prefix": list(parent_check_prefix),
            "actual_L_shift": [parent_check_state.linear_complexity, parent_check_state.shift],
            "backup_coefficients": list(parent_check_state.backup_coefficients),
            "recovered_prefix": list(parent_check_recovered),
            "inverse_matches": parent_check_recovered == parent_check_prefix,
        },
        "inverse_case_partition": [
            "L=0, shift=5: (0,0,0,0)",
            "L=4, shift=1: first three symbols are zero; S3=C4",
            "L=3, shift=2: first two symbols are zero; S2=C3 and S3=C1*C3",
            "L=2, shift=3: S0=0,S1!=0; S1=b, S2=C1*S1, then recover S3 from C2",
            "L=1, shift=4: S0=b, r=C1, and S1=r*S0,S2=r*S1,S3=r*S2",
            "L=3, shift=1: last update at S3; r=B1, S0=b/C3,S1=r*S0,S2=r*S1,S3=b+r*S2",
            "L=2, shift=2: last update at S2; r=B1, alpha=C1+r, e=C2+alpha*r, S0=b/e,S1=r*S0,S2=b+r*S1,S3=alpha*b+r*S2+e*S1",
        ],
        "resource_implication": {
            "complete_state_bits": 78,
            "prefix_bits": 48,
            "state_map_injective": True,
            "proof_basis": "The algebraic inverse partitions all reachable four-step BM states by (L,shift) and reconstructs the four input words in each branch.",
            "inplace_information_floor": 870,
            "arithmetic_workspace_headroom_under_900": 30,
            "native_encoder_constructed": False,
            "native_gate_cost": None,
        },
        "decision": "The full four-symbol BM state is injective over any field in characteristic 2 under this standard update convention. A 78-bit state can in principle replace the 48 consumed input bits using 30 additional qubits, but no reversible circuit or cost reduction has been established.",
    }
    RECEIPT.parent.mkdir(parents=True, exist_ok=True)
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
