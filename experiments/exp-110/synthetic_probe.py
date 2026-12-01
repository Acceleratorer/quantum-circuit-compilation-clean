#!/usr/bin/env python3
"""Exhaustive boolean probe for the paired-return gap selector ABI.

This is deliberately a source-law probe, not a circuit build. It checks all
16 combinations of B,C,F,C2 and records the two documented adjacent-gap laws.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def base(b: int, c: int, f: int, c2: int) -> dict[str, int]:
    # dqi_z2_pdr.py, _route_rest (original selector form).
    o = int((not c) and (not f))
    h2 = int((not b) and (not c) and (not f))
    s_l = int((not b) and (not c2) and (not o))
    s_u2 = int((not b) and c and (not c2) and (not f))
    return {"o": o, "h2": h2, "sL": s_l, "sU2": s_u2, "z0_enable": int(not b)}


def repaired(b: int, c: int, f: int, c2: int) -> dict[str, int]:
    # dqi_int_pdrfix.py, _route_rest (v2 selector form).
    o = int((not c) and (not f))
    h2 = int((not b) and o)
    s_l = int((not b) and (not c2) and (not o))
    s_u2 = int((not b) and c2 and (c ^ f))
    # hD=B*C toggles Z0's low bit around the existing [not B]q0 product.
    z0_enable = int((not b) or (b and c))
    return {"o": o, "h2": h2, "sL": s_l, "sU2": s_u2, "z0_enable": z0_enable}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    rows = []
    for b in (0, 1):
        for c in (0, 1):
            for f in (0, 1):
                for c2 in (0, 1):
                    rows.append({
                        "B": b, "C": c, "F": f, "C2": c2,
                        "base": base(b, c, f, c2),
                        "repaired": repaired(b, c, f, c2),
                    })

    # Law 1: B=C=1 must restore s_L through Z0.
    law_bc = [r for r in rows if r["B"] == 1 and r["C"] == 1]
    law_bc_pass = all(r["repaired"]["z0_enable"] == 1 for r in law_bc)

    # Law 2: B=C=0,F=C2=1 must add s_(U-4) through sU2.
    law_fc2 = [r for r in rows if (r["B"], r["C"], r["F"], r["C2"]) == (0, 0, 1, 1)]
    law_fc2_pass = law_fc2[0]["repaired"]["sU2"] == 1

    # Law 3 from the source note: B=C2=0,C=F=1 needs q0' * s_(U-3)
    # plus s_(U-4). The selector can supply s_(U-3), but the current patch
    # does not supply the additional s_(U-4) term.
    law_cf = [r for r in rows if (r["B"], r["C"], r["F"], r["C2"]) == (0, 1, 1, 0)]
    law_cf_partial = law_cf[0]["repaired"]["sL"] == 1
    law_cf_full = law_cf_partial and law_cf[0]["repaired"]["sU2"] == 1

    result = {
        "experiment": "exp-110",
        "probe": "paired_return_gap_selector_truth_table",
        "state_count": len(rows),
        "rows": rows,
        "laws": {
            "B_and_C_double_gap_route": {"pass": law_bc_pass, "states": law_bc},
            "F_and_C2_adjacent_gap": {"pass": law_fc2_pass, "states": law_fc2},
            "C_and_F_adjacent_gap": {
                "partial_selector_pass": law_cf_partial,
                "full_law_pass": law_cf_full,
                "states": law_cf,
                "unrepaired": not law_cf_full,
            },
        },
        "decision": "ABI_PROBE_PASS_WITH_UNREPAIRED_ADJACENT_LAW" if law_bc_pass and law_fc2_pass and not law_cf_full else "REVIEW",
        "full_build_admission": False,
        "reason": "The B,C and F,C2 laws match the source patch; the C,F law remains partial, exactly as the module note warns.",
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
