#!/usr/bin/env python3
"""Candidate C,F adjacent-gap repair for the paired return route.

This is a pure GF(2^12)/boolean model. It is intentionally not wired into the
large DQI generator. The source law says that when B=C2=0 and C=F=1, the
existing s_(U-3) route must become q0_(U-3)'*s_(U-3) plus s_(U-4).
"""
from __future__ import annotations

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


def missing_law_active(B: int, C: int, F: int, C2: int) -> bool:
    return (not B) and C and F and (not C2)


def candidate_delta(B: int, C: int, F: int, C2: int, q0_u3: int, s_u3: int, s_u4: int) -> int:
    """Return the extra route word required by the missing source law."""
    if not missing_law_active(B, C, F, C2):
        return 0
    return gf12_mul(q0_u3, s_u3) ^ (s_u4 & 0xFFF)


def resource_estimate(payloads: int = 2, block_directions: int = 8) -> dict[str, int | float]:
    """Conservative static estimate for a controlled GF12 product.

    A masked 12-bit word costs 12 ANDs, one GF12 product costs 42 T, the
    conditional s_(U-4) route costs 12 CCX, and a four-literal flag costs six
    AND/uncompute Toffolis. This intentionally charges both directions.
    """
    flag_t = 6
    masked_product_t = 12 + 42
    s_u4_t = 12
    per_payload_t = masked_product_t + s_u4_t
    per_block_direction_t = flag_t + payloads * per_payload_t
    total_t = block_directions * per_block_direction_t
    return {
        "payloads": payloads,
        "block_directions": block_directions,
        "flag_t": flag_t,
        "masked_gf12_product_t": masked_product_t,
        "conditional_s_u4_t": s_u4_t,
        "per_payload_t": per_payload_t,
        "per_block_direction_t": per_block_direction_t,
        "total_t": total_t,
        "required_gate_reduction_t": 57861,
        "fraction_of_gate": total_t / 57861,
    }


def exhaustive() -> dict[str, object]:
    rows = []
    for B in (0, 1):
        for C in (0, 1):
            for F in (0, 1):
                for C2 in (0, 1):
                    active = missing_law_active(B, C, F, C2)
                    delta = candidate_delta(B, C, F, C2, 0x2A5, 0x39B, 0x1D7)
                    rows.append({"B": B, "C": C, "F": F, "C2": C2, "active": active, "delta": delta})
    active_rows = [row for row in rows if row["active"]]
    assert len(active_rows) == 1
    assert active_rows[0]["delta"] == (gf12_mul(0x2A5, 0x39B) ^ 0x1D7)
    return {
        "state_count": len(rows),
        "active_state_count": len(active_rows),
        "active_state": active_rows[0],
        "resource": resource_estimate(),
        "status": "PURE_LAW_PASS_RESOURCE_FAIL",
        "decision": "component_probe_only",
    }


if __name__ == "__main__":
    import json
    print(json.dumps(exhaustive(), indent=2))
