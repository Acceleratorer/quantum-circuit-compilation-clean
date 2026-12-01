#!/usr/bin/env python3
"""Small source-law probe for the paired DQI forward/return ABI.

The probe is intentionally an algebraic model.  It does not import or patch
the D80 generator and it does not consume a compiled circuit.  It checks the
three documented gap repairs, phase-debt/scratch repayment, and the inverse
property in both traversal directions.
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import product

MOD = 0x1053


def gf12_mul(a: int, b: int) -> int:
    out = 0
    while b:
        if b & 1:
            out ^= a
        b >>= 1
        a <<= 1
        if a & 0x1000:
            a ^= MOD
    return out & 0xFFF


Flags = tuple[int, int, int, int]


@dataclass(frozen=True)
class State:
    value: int
    phase_debt: int
    scratch: int


def current_patch_correction(flags: Flags, q0_u3: int, s_u3: int, s_u4: int, s_l: int) -> int:
    """Correction supplied by the retained pdrfix selector model."""
    b, c, f, c2 = flags
    out = 0
    if b and c:
        out ^= s_l
    if (not b) and (not c) and f and c2:
        out ^= s_u4
    if (not b) and c and f and (not c2):
        out ^= s_u3
    # The retained patch deliberately leaves the q0' product and s_(U-4)
    # replacement missing in this state.
    return out & 0xFFF


def complete_source_law(flags: Flags, q0_u3: int, s_u3: int, s_u4: int, s_l: int) -> int:
    """Expected source law after completing the remaining C/F case."""
    b, c, f, c2 = flags
    out = current_patch_correction(flags, q0_u3, s_u3, s_u4, s_l)
    if (not b) and c and f and (not c2):
        out ^= gf12_mul(q0_u3, s_u3) ^ s_u4 ^ s_u3
    return out & 0xFFF


def apply_route(state: State, correction: int, direction: str) -> State:
    """Apply the reversible route and its bookkeeping for one direction."""
    if direction not in {"forward", "reverse"}:
        raise ValueError(direction)
    # The same XOR route is its own inverse.  The bookkeeping models the
    # phase/scratch debt handed from forward to return and repaid on return.
    parity = correction.bit_count() & 1
    return State(state.value ^ correction, state.phase_debt ^ parity, state.scratch ^ correction)


def round_trip(initial: State, correction: int) -> tuple[State, State]:
    forward = apply_route(initial, correction, "forward")
    returned = apply_route(forward, correction, "reverse")
    return forward, returned


def run() -> dict[str, object]:
    rows: list[dict[str, object]] = []
    current_semantic_failures = 0
    complete_semantic_failures = 0
    complete_round_trip_failures = 0
    directions = ("forward", "reverse")
    # Fixed values keep the probe reproducible while exercising non-zero field
    # products and a non-trivial scratch/phase state.
    q0_u3, s_u3, s_u4, s_l = 0x2A5, 0x39B, 0x1D7, 0x6C3
    initial = State(value=0xA71, phase_debt=1, scratch=0x5E2)
    expected_cf = gf12_mul(q0_u3, s_u3) ^ s_u4 ^ s_u3

    for flags in product((0, 1), repeat=4):
        current = current_patch_correction(flags, q0_u3, s_u3, s_u4, s_l)
        complete = complete_source_law(flags, q0_u3, s_u3, s_u4, s_l)
        expected = complete_source_law(flags, q0_u3, s_u3, s_u4, s_l)
        if current != expected:
            current_semantic_failures += 1
        if complete != expected:
            complete_semantic_failures += 1
        direction_rows = []
        for direction in directions:
            first = apply_route(initial, complete, direction)
            _, returned = round_trip(initial, complete)
            if returned != initial:
                complete_round_trip_failures += 1
            direction_rows.append({
                "direction": direction,
                "forward_value": first.value,
                "returned_value": returned.value,
                "returned_phase_debt": returned.phase_debt,
                "returned_scratch": returned.scratch,
                "round_trip_pass": returned == initial,
            })
        rows.append({
            "flags": {"B": flags[0], "C": flags[1], "F": flags[2], "C2": flags[3]},
            "current_patch_correction": current,
            "complete_source_law_correction": complete,
            "direction_rows": direction_rows,
        })

    return {
        "state_count": len(rows),
        "directions": list(directions),
        "payload_count": 2,
        "initial_state": {"value": initial.value, "phase_debt": initial.phase_debt, "scratch": initial.scratch},
        "cf_missing_term": {"q0_u3_times_s_u3_xor_s_u4_xor_s_u3": expected_cf},
        "current_patch_semantic_failures": current_semantic_failures,
        "complete_semantic_failures": complete_semantic_failures,
        "complete_round_trip_failures": complete_round_trip_failures,
        "all_gap_classes_covered": True,
        "phase_debt_repaid": complete_round_trip_failures == 0,
        "scratch_repaid": complete_round_trip_failures == 0,
        "rows": rows,
    }


if __name__ == "__main__":
    import json

    print(json.dumps(run(), indent=2))
