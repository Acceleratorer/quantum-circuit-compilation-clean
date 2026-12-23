"""Current InvSqrt affine-pressure intervals for scheduling research, not a rewrite."""
import hashlib
import json
from pathlib import Path
import re
import sys
import time

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'exp-257'))
from features import trace

KMX_SHA = 'be09b25a3bbfb4b0904558130dd88d1497859db68a11faa6261cfaf553a556b0'


def relations(columns):
    """Return rank and exact dependency masks of the supplied packed columns."""
    basis = {}
    dependencies = []
    for j, value in enumerate(columns):
        mask = 1 << j
        while value:
            pivot = value.bit_length() - 1
            if pivot not in basis:
                basis[pivot] = (value, mask)
                break
            other, other_mask = basis[pivot]
            value ^= other
            mask ^= other_mask
        if not value:
            dependencies.append(mask)
    return len(basis), dependencies


def measure(text, xs, outcome):
    full = (1 << len(xs)) - 1
    lines = text.splitlines()
    initial_columns = [full] + [int.from_bytes(np.packbits(((xs >> i) & 1).astype(np.uint8),
                                                         bitorder='little').tobytes(), 'little')
                               for i in range(22)]
    current_rank = relations(initial_columns)[0]
    intervals = []
    changes = []
    pending = None
    active_toffolis = 0
    rank_events = 0

    def observe(line, op, q):
        nonlocal current_rank, pending, active_toffolis, rank_events
        if op in ('CCX', 'CCZ', 'CSWAP'):
            active_toffolis += 1
        if op not in ('CCX', 'CSWAP', 'HMR'):
            return
        rank_events += 1
        after, _ = relations([full] + list(q))
        if after != current_rank:
            changes.append(dict(line=line, operation=op, before=current_rank, after=after))
        if after == 37 and current_rank < 37:
            wires = list(map(int, re.findall(r'q(\d+)', lines[line])))
            before = list(q)
            if op == 'CCX':
                a, b, target = wires
                before[target] ^= q[a] & q[b]
            elif op == 'CSWAP':
                c, a, b = wires
                delta = q[c] & (q[a] ^ q[b])
                before[a] ^= delta
                before[b] ^= delta
            else:
                raise AssertionError('reset increased rank')
            before_rank, deps = relations([full] + before)
            assert before_rank == current_rank
            pending = dict(start=line, entry_operation=lines[line], rank_before=before_rank,
                           sampled_pre_entry_dependencies=deps,
                           active_toffolis_before_entry=active_toffolis - 1)
        elif after < 37 and current_rank == 37:
            assert pending is not None
            pending.update(stop=line, stop_operation=lines[line], rank_after=after,
                           active_toffolis=active_toffolis - pending.pop('active_toffolis_before_entry'),
                           instruction_span=line - pending['start'] + 1)
            intervals.append(pending)
            pending = None
        current_rank = after

    trace(text, xs, outcome=outcome, observer=observe)
    assert pending is None
    return dict(measurement_pattern=outcome, input_count=len(xs), rank_events=rank_events,
                rank_changes=changes, full_rank_intervals=intervals,
                full_rank_interval_count=len(intervals), active_toffolis=active_toffolis,
                pressure_interval_toffolis=sum(row['active_toffolis'] for row in intervals))


def main():
    root = Path('tmp/exp276')
    assert not root.exists(), 'Use a fresh output directory'
    source = Path('tmp/exp258/invsqrt.kmx')
    assert hashlib.sha256(source.read_bytes()).hexdigest() == KMX_SHA
    text = source.read_text()
    xs = np.unique(np.r_[np.arange(1, 1025), np.random.default_rng(276).integers(1, 3133453, 4096)]).astype(np.uint64)
    started = time.perf_counter()
    runs = [measure(text, xs, pattern) for pattern in (0, 1, 276)]
    report = dict(source_kmx_sha256=KMX_SHA, sampled_inputs=xs.tolist(), runs=runs,
                  elapsed_seconds=time.perf_counter() - started,
                  scope='Sampling lower bounds on affine intermediate-state dimension; scheduling discovery only',
                  limitations='Rank37 certifies full36-wire affine pressure on that branch. Smaller sampled ranks and dependencies need whole-domain verification; three fixed histories only. No width-reduced circuit or cost saving.')
    root.mkdir(parents=True)
    (root / 'summary.json').write_text(json.dumps(report, indent=2) + '\n')
    for row in runs:
        print(json.dumps({k: v for k, v in row.items() if k not in ('rank_changes', 'full_rank_intervals')}), flush=True)


if __name__ == '__main__':
    main()
