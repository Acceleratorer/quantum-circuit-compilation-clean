"""Active-only identity screen for the pinned benign InvSqrt source."""
import hashlib
import json
from pathlib import Path
import sys
import time

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'exp-257'))
from features import trace

SOURCE = Path('tmp/exp258/invsqrt.kmx')
KMB = Path('tmp/exp258/inputs/invsqrt.kmb')
SOURCE_SHA = 'be09b25a3bbfb4b0904558130dd88d1497859db68a11faa6261cfaf553a556b0'
KMB_SHA = '41ac27107e5494356d00fc8f5533ee6ef4729b0d3546183e10b5016c8806f18b'
PATTERNS = (0, 1, 275, 276)
MAX_X = 3133452


def action(op, wires, q):
    a, b, c = (q[i] for i in wires)
    if op == 'CCX':
        return a & b
    if op == 'CCZ':
        return a & b & c
    assert op == 'CSWAP'
    return a & (b ^ c)


def screen(text, xs):
    gates = {}
    for line, raw in enumerate(text.splitlines()):
        p = raw.split()
        if p and p[0] in ('CCX', 'CCZ', 'CSWAP'):
            gates[line] = (p[0], tuple(int(w[1:]) for w in p[1:4]))
    active = set()
    nonidentity = set()
    rows = []
    for pattern in PATTERNS:
        seen, nonzero = set(), set()

        def observe(line, op, q):
            if line in gates:
                seen.add(line)
                if action(op, gates[line][1], q):
                    nonzero.add(line)

        trace(text, xs, outcome=pattern, observer=observe)
        active.update(seen)
        nonidentity.update(nonzero)
        rows.append(dict(pattern=pattern, active_gate_count=len(seen),
                         nonidentity_gate_count=len(nonzero),
                         identity_when_active_lines_1based=sorted(i+1 for i in seen-nonzero)))
    return dict(input_count=len(xs), gate_count=len(gates), active_gate_count=len(active),
                never_active_lines_1based=sorted(i+1 for i in gates.keys()-active),
                identity_when_active_lines_1based=sorted(i+1 for i in active-nonidentity),
                patterns=rows)


def main():
    output = Path('tmp/exp275/identity_audit.json')
    assert not output.exists(), 'Preserve existing audit; use a fresh output artifact'
    output.parent.mkdir(parents=True, exist_ok=True)
    start = time.perf_counter()
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == SOURCE_SHA
    assert hashlib.sha256(KMB.read_bytes()).hexdigest() == KMB_SHA
    text = SOURCE.read_text()
    # 2,557 strata including endpoints, then distinct seeded random additions.
    selected = set(np.linspace(1, MAX_X, 2557, dtype=np.uint64).tolist())
    rng = np.random.default_rng(275)
    while len(selected) < 5113:
        selected.add(int(rng.integers(1, MAX_X+1)))
    xs = np.asarray(sorted(selected), dtype=np.uint64)
    metadata = dict(source=str(SOURCE), source_sha256=SOURCE_SHA, kmb=str(KMB),
                    kmb_sha256=KMB_SHA, tracer_sha256=hashlib.sha256(
                        (Path(__file__).resolve().parents[1]/'exp-257'/'features.py').read_bytes()).hexdigest(),
                    measurement_patterns=list(PATTERNS), legal_x_range=[1, MAX_X],
                    smoke_inputs_sha256=hashlib.sha256(xs.astype('<u8').tobytes()).hexdigest(),
                    limitation='Four fixed measurement patterns only; not an all-measurement-histories proof. Smoke inputs are sampled.',
                    smoke=screen(text, xs))
    if metadata['smoke']['identity_when_active_lines_1based']:
        metadata['full'] = screen(text, np.arange(1, MAX_X+1, dtype=np.uint64))
        metadata['status'] = 'full_x_fixed_history_screen_complete'
    else:
        metadata['status'] = 'no_smoke_identity_candidates_full_x_skipped'
    metadata['elapsed_seconds'] = round(time.perf_counter()-start, 3)
    output.write_text(json.dumps(metadata, indent=2)+'\n')
    print(json.dumps(metadata), flush=True)


if __name__ == '__main__':
    main()
