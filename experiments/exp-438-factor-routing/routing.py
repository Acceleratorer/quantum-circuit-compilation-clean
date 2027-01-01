"""Compare controlled products and routed operands on the same prefix."""
import argparse
import json
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parent / "exp-437-eighth-feedback"))
import state8
from eighth import extra, fifth, sixth_step, seventh_step, sixth, seventh, state7, update
from encoder import masked_product


def feedback(step, offset):
    def apply(b, q):
        def masked(builder, x, y, target, control, _scratch):
            masked_product(builder, x, y, target, control, q[offset:offset+12])
        step(b, q, multiply=masked)
    return apply


def blocks(routed, updates_only=False):
    # B3 is empty at step five. C5 and C6 are cleared before the
    # discrepancy corrections at steps six and seven, respectively.
    def select(step, offset):
        return feedback(step, offset) if routed and not updates_only else step

    return [
        update(select(fifth, 882), routed=routed),
        update(select(sixth_step, 48), sixth=True, routed=routed),
        state7.update7(select(seventh_step, 60), routed=routed),
        state8.update8(routed=routed),
    ]


def cost(block):
    return sum(line.split()[0] in {"CCX", "CSWAP"} for line in str(block).splitlines())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--updates-only", action="store_true")
    args = parser.parse_args()
    stem = "routed" if args.updates_only else "full"
    report = "costs.json" if args.updates_only else "full_costs.json"
    prefix = sixth.initial_bank(extra)
    before, after = blocks(False), blocks(True, args.updates_only)
    costs = {str(i): {"original": cost(a), "routed": cost(b)}
             for i, (a, b) in enumerate(zip(before, after, strict=True), 5)}
    print(costs, flush=True)
    original = prefix
    circuit = prefix
    for a, b in zip(before, after, strict=True):
        original = original + a
        circuit = circuit + b
    old = json.loads((state8.OUT / "state8.json").read_text())
    path = OUT / "original.kmb"
    original.to_file(path, format="kmb")
    if seventh.audit.sha256(path) != old["forward"]["sha256"]:
        raise ValueError("Exp-437 baseline changed")
    if cost(circuit) >= cost(original):
        raise ValueError("no savings")
    seventh.check(circuit, state8.panels(), 900, state8.reference, stem, out=OUT)
    (OUT / report).write_text(json.dumps(costs, indent=2) + "\n")
