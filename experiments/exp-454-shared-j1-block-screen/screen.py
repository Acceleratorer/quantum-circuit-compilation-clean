"""Measure common-prefix sharing plus quantum-controlled suffix cost for m=2..5."""
from collections import Counter
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments" / "exp-442-gap-block"))
import block


def op_counts(circuit):
    return Counter(
        line.split()[0]
        for line in str(circuit).splitlines()
        if line and not line.startswith("#")
    )


def main():
    ms = list(range(2, 6))
    circuits = {m: block.build(m) for m in ms}
    lines = {m: str(circuit).splitlines() for m, circuit in circuits.items()}
    limit = min(map(len, lines.values()))
    common = next(
        i for i in range(limit)
        if len({branch[i] for branch in lines.values()}) != 1
    )
    common_ops = Counter(line.split()[0] for line in lines[ms[0]][:common])
    totals = {m: op_counts(circuits[m]) for m in ms}
    suffix = {
        op: sum(counts[op] - common_ops[op] for counts in totals.values())
        for op in {key for counts in totals.values() for key in counts}
    }
    result = {
        "experiment": "exp-454",
        "status": "negative_resource_screen",
        "source": "experiments/exp-442-gap-block/block.py::build(m)",
        "m_values": ms,
        "branch_width_qubits": {str(m): circuits[m].num_qubits for m in ms},
        "branch_operations": {
            str(m): dict(sorted(totals[m].items())) for m in ms
        },
        "exact_common_prefix_lines": common,
        "exact_common_prefix_operations": dict(sorted(common_ops.items())),
        "controlled_suffix_operations": dict(sorted(suffix.items())),
        "minimum_controlled_suffix_toffoli_like": suffix.get("CX", 0) + suffix.get("SWAP", 0),
        "uncontrolled_shared_prefix_toffoli_like": common_ops.get("CCX", 0),
        "reserve_toffoli_like": 82056.065,
        "minimum_modeled_toffoli_like": common_ops.get("CCX", 0) + suffix.get("CX", 0) + suffix.get("SWAP", 0),
        "controlled_branch_ccx_and_selector_cost_included": False,
        "simulator_run": False,
        "official_verifier_run": False,
        "conclusion": "Exact-prefix sharing plus quantum-controlled branch suffixes exceeds the reserve before controlled CCX and selector costs.",
    }
    out = Path(__file__).resolve().parent / "result.json"
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
