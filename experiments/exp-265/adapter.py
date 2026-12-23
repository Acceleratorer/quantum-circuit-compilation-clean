"""Read-only, SHA-bound audit of the current InvSqrt final routing network.

No magnitude-class assumptions, phase equivalence claims, or route search.
"""
from pathlib import Path
from collections import Counter
import argparse
import hashlib
import io
import json
import re

KMB_SHA = '41ac27107e5494356d00fc8f5533ee6ef4729b0d3546183e10b5016c8806f18b'
FLAGS = (25, 26, 28, 29, 31, 32, 33)
DATA = tuple(range(20))


def parse(line):
    return line.split()[0], tuple(map(int, re.findall(r'q(\d+)', line)))


def locate(lines):
    """Use the final controlled-swap cluster and its semantic boundaries."""
    gates = [parse(line) for line in lines]
    last = max(i for i, (op, _) in enumerate(gates) if op == 'CSWAP')
    start = last
    while start and gates[start - 1][0] in {'CX', 'SWAP', 'CSWAP', 'CZ', 'Z'}:
        start -= 1
    # Exclude measurement phase repair and incoming control-accumulator cleanup.
    while gates[start][0] in {'CZ', 'Z'} or (
            gates[start][0] == 'CX' and gates[start][1][0] in FLAGS
            and gates[start][1][1] == 23):
        start += 1
    end = next(i for i in range(last + 1, len(gates))
               if gates[i][0] == 'CX' and gates[i][1][1] in FLAGS)
    assert all(op in {'CX', 'SWAP', 'CSWAP', 'CZ', 'Z'} for op, _ in gates[start:end])
    assert all(' if ' not in line for line in lines[start:end]
               if line.split()[0] in {'CX', 'SWAP', 'CSWAP'})
    return start, end, gates[start:end]


def replay(gates, profile, reverse=False):
    # Bit 22 is the affine constant; bits 0..21 are actual selected output bits.
    q = [1 << i if i < 22 else 0 for i in range(36)]
    for i, wire in enumerate(FLAGS):
        q[wire] = ((profile >> i) & 1) << 22
    for op, wires in reversed(gates) if reverse else gates:
        if op == 'CX':
            a, b = wires
            q[b] ^= q[a]
        elif op == 'SWAP':
            a, b = wires
            q[a], q[b] = q[b], q[a]
        elif op == 'CSWAP':
            c, a, b = wires
            assert q[c] in (0, 1 << 22), ('data-dependent control', c)
            if q[c]:
                q[a], q[b] = q[b], q[a]
        else:
            assert op in {'CZ', 'Z'}
    return q


def extract(lines):
    selected = [parse(line)[1][0] for line in lines
                if line.startswith('APPEND_TO_REGISTER ') and line.endswith(' r0')]
    assert selected == list(range(22))
    assert 'REGISTER r0 "x"' in lines
    start, end, gates = locate(lines)
    swaps = [(start + i, w) for i, (op, w) in enumerate(gates) if op == 'CSWAP']
    assert all(c == 23 and a % 2 == b % 2 for _, (c, a, b) in swaps if 35 not in (a, b))
    control = 0
    actions = []
    for offset, (op, wires) in enumerate(gates):
        if op == 'CX' and wires[1] == 23:
            assert wires[0] in FLAGS
            control ^= 1 << FLAGS.index(wires[0])
        elif op == 'CSWAP':
            c, a, b = wires
            assert c == 23
            lane = (b if a == 35 else a) % 2
            actions.append(dict(line_zero_based=start + offset, control_flag_mask=control,
                                control_flag_wires=[w for i, w in enumerate(FLAGS) if control >> i & 1],
                                targets=[a, b], lane=lane))
    assert control == 0
    assert Counter(a['lane'] for a in actions) == {0: 14, 1: 14}
    profiles = []
    for profile in range(128):
        inverse = replay(gates, profile, True)
        assert inverse[23] == inverse[35] == 0
        assert inverse[20:22] == [1 << 20, 1 << 21]
        assert all(inverse[w] == ((profile >> i) & 1) << 22 for i, w in enumerate(FLAGS))
        lanes = []
        for lane in (0, 1):
            assert all(not (inverse[w] & sum(1 << k for k in range(22) if k % 2 != lane))
                       for w in range(lane, 20, 2))
            lanes.append([sum(((inverse[w] >> (2 * k + lane)) & 1) << k for k in range(10))
                          for w in range(lane, 20, 2)])
        assert lanes[0] == lanes[1], ('lane mismatch', profile)
        # Forward application composed with reverse-extracted maps is identity.
        forward = replay(gates, profile)
        for wire in DATA:
            composed = 0
            for bit in range(22):
                if forward[wire] >> bit & 1:
                    composed ^= inverse[bit]
            assert composed == 1 << wire
        profiles.append(dict(profile=profile, inverse_lane_rows=lanes[0],
                             activations=[int((profile & a['control_flag_mask']).bit_count() % 2)
                                          for a in actions]))
    return dict(region_zero_based_half_open=[start, end],
                boundary_discovery='final CSWAP cluster; preceding measurement/cleanup; following flag mutation',
                baseline_region_gate_counts=dict(Counter(op for op, _ in gates)),
                baseline_total_cswap=sum(line.startswith('CSWAP ') for line in lines),
                selected_output_bits=selected, selected_register='r0 / x', routed_output_bits=list(DATA),
                untouched_selected_output_bits=[20, 21], scratch_zero_at_boundaries=[23, 35],
                flag_profile_wire_order=list(FLAGS), lane_agreement_all_128_profiles=True,
                baseline_lane_cswap_counts=[14, 14],
                actions=actions, profiles=profiles,
                magnitude_class_mapping_validated=False,
                exp222_direct_reuse=False,
                limitation='All flag profiles audited; legal magnitude-class flag mapping and phases not established.')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--kmb', type=Path, default=Path('tmp/exp258/inputs/invsqrt.kmb'))
    parser.add_argument('--kmx', type=Path, default=Path('tmp/exp258/invsqrt.kmx'))
    parser.add_argument('--output', type=Path, default=Path('tmp/exp265/route_audit.json'))
    args = parser.parse_args()
    assert hashlib.sha256(args.kmb.read_bytes()).hexdigest() == KMB_SHA, 'KMB SHA mismatch'
    import kickmix as km
    fresh = io.BytesIO()
    km.Circuit.from_file(str(args.kmb), format='kmb').to_file(fresh, format='kmx')
    lines = args.kmx.read_text().splitlines()
    assert fresh.getvalue().decode().splitlines() == lines, 'KMB/dumped KMX line mismatch'
    report = extract(lines)
    report.update(kmb=str(args.kmb.resolve()), kmb_sha256=KMB_SHA,
                  kmx=str(args.kmx.resolve()), kmx_sha256=hashlib.sha256(args.kmx.read_bytes()).hexdigest(),
                  fresh_kmx_sha256=hashlib.sha256(fresh.getvalue()).hexdigest(),
                  kmb_to_kmx_verified=True, kmb_kmx_comparison='exact lines, newline conventions normalized')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({k: v for k, v in report.items() if k not in {'profiles', 'actions'}}, indent=2))


if __name__ == '__main__':
    main()
