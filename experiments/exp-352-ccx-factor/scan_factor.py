"""Count safe shared-control CCX factoring opportunities in a KMX stream."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import time
from typing import Iterable


METADATA = {"INFO_TAG", "REGISTER", "APPEND_TO_REGISTER", "DEBUG_PRINT"}
COMMUTING_GATES = {"X", "CX", "CCX", "CCZ", "CZ", "SWAP", "CSWAP", "Z", "Z_POW", "R"}


def quantum_args(tokens: list[str]) -> tuple[int, ...]:
    return tuple(int(token[1:]) for token in tokens if token.startswith("q") and token[1:].isdigit())


def scan_lines(lines: Iterable[str]) -> dict:
    """Find same-target CCX pairs with one shared control and only disjoint gates between."""
    last_touch: dict[int, int] = {}
    last_ccx_by_target: dict[int, tuple[int, set[int], int]] = {}
    scope = 0
    op_index = 0
    physical_lines = ccx_total = unconditional_ccx = conditional_ccx = 0
    safe_matches = adjacent_matches = within_16 = max_gap = 0

    for physical_lines, line in enumerate(lines, 1):
        tokens = line.split()
        if not tokens:
            continue
        op = tokens[0]
        if op in METADATA:
            continue
        if op == "PUSH_CONDITION":
            scope += 1
            last_ccx_by_target.clear()
            continue
        if op == "POP_CONDITION":
            scope = max(0, scope - 1)
            last_ccx_by_target.clear()
            continue

        condition = None
        if len(tokens) >= 3 and tokens[-2] == "if":
            condition = tokens[-1]
            tokens = tokens[:-2]
        qargs = quantum_args(tokens[1:])

        if op.startswith("BIT_") or op == "HMR":
            last_ccx_by_target.clear()
            op_index += 1
            continue

        if op == "CCX" and len(qargs) == 3:
            ccx_total += 1
            if condition is None:
                unconditional_ccx += 1
                controls = set(qargs[:2])
                target = qargs[2]
                previous = last_ccx_by_target.get(target)
                if previous is not None and previous[2] == scope:
                    previous_index, previous_controls, _ = previous
                    shared = controls & previous_controls
                    if len(shared) == 1:
                        involved = controls | previous_controls | {target}
                        if all(last_touch.get(qubit, -1) <= previous_index for qubit in involved):
                            gap = op_index - previous_index - 1
                            safe_matches += 1
                            adjacent_matches += gap == 0
                            within_16 += gap < 16
                            max_gap = max(max_gap, gap)
                last_ccx_by_target[target] = (op_index, controls, scope)
            else:
                conditional_ccx += 1
                last_ccx_by_target.clear()
            for qubit in qargs:
                last_touch[qubit] = op_index
        else:
            if condition is not None or op not in COMMUTING_GATES:
                last_ccx_by_target.clear()
            for qubit in qargs:
                last_touch[qubit] = op_index
        op_index += 1

    return {
        "physical_lines": physical_lines,
        "semantic_operations": op_index,
        "ccx_total": ccx_total,
        "unconditional_ccx": unconditional_ccx,
        "inline_conditioned_ccx": conditional_ccx,
        "adjacent_factorable": adjacent_matches,
        "factorable_within_16_operations": within_16,
        "factorable_after_disjoint_gates_any_distance": safe_matches,
        "max_intervening_operations": max_gap,
        "rule": (
            "same target, exactly one shared control; both CCX are unconditional in the same "
            "PUSH_CONDITION epoch; no intervening operation touches any involved qubit; "
            "condition, bit, measurement, unknown-op and scope boundaries stop the search"
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kmx", type=Path, help="KMX file exported from the exact source build")
    parser.add_argument("--out", type=Path, help="optional JSON receipt path")
    args = parser.parse_args()
    started = time.monotonic()
    with args.kmx.open("r", encoding="utf-8") as source:
        result = scan_lines(source)
    result["elapsed_seconds"] = round(time.monotonic() - started, 1)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
