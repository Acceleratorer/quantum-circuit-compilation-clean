"""Generic boundary-coordinate data audit, conditional on a sampled relation."""
from collections import Counter
import hashlib
import json
from pathlib import Path

KMX = Path('tmp/exp258/invsqrt.kmx')
PRESSURE = Path('tmp/exp276/summary.json')
KMX_SHA = 'be09b25a3bbfb4b0904558130dd88d1497859db68a11faa6261cfaf553a556b0'


def parity(x):
    return x.bit_count() & 1


def matvec(rows, x):
    return sum(parity(row & x) << j for j, row in enumerate(rows))


def inverse(rows):
    n = len(rows)
    augmented = [row | (1 << (n+j)) for j, row in enumerate(rows)]
    for col in range(n):
        pivot = next((j for j in range(col,n) if (augmented[j] >> col) & 1), None)
        if pivot is None:
            return None
        augmented[col], augmented[pivot] = augmented[pivot], augmented[col]
        for j in range(n):
            if j != col and ((augmented[j] >> col) & 1):
                augmented[j] ^= augmented[col]
    return [row >> n for row in augmented]


def rank(rows):
    basis = {}
    for row in rows:
        while row:
            pivot = row.bit_length()-1
            if pivot not in basis:
                basis[pivot] = row
                break
            row ^= basis[pivot]
    return len(basis)


def classify(rows, u, a_linear, b_linear):
    inv = inverse(rows)
    if inv is None:
        return dict(status='M_singular', M_rank=rank(rows))
    v = matvec(inv, u)
    shifts = [parity(a_linear & v), parity(b_linear & v)]
    return dict(status='generic_data_isometry' if not any(shifts) else 'control_changes_along_v',
                M_rank=len(rows), v=v, control_shifts=shifts, nonlinear_output_mask=u)


def audit(lines, start, stop, dep, nq=36):
    region = [line.split() for line in lines[start:stop+1]]
    data = {'X','CX','SWAP','CCX','HMR'}
    phases = {'Z','CZ','CCZ','Z_POW','NEG'}
    if not region or region[0][0] != 'CCX' or region[-1][0] != 'HMR':
        return dict(status='excluded', reason='entry_or_exit')
    if sum(p[0] in ('CCX','CCZ','CSWAP') for p in region) != 1:
        return dict(status='excluded', reason='other_toffoli')
    if any(p[0] in ('PUSH_CONDITION','POP_CONDITION') for p in region):
        return dict(status='excluded', reason='condition_stack')
    if any('if' in p and p[0] in data for p in region):
        return dict(status='excluded', reason='conditional_data')
    if sum(p[0] == 'HMR' for p in region) != 1:
        return dict(status='excluded', reason='intermediate_HMR')
    if any(p[0] not in data | phases for p in region):
        return dict(status='excluded', reason='unsupported_operation')
    a,b,target = (int(w[1:]) for w in region[0][1:4])
    if len({a,b,target}) != 3 or not ((dep >> (target+1)) & 1):
        return dict(status='excluded', reason='dependency_missing_entry_target')
    others = [j for j in range(nq) if j != target]
    q = [0]*nq
    for i,j in enumerate(others):
        q[j] = 1 << (i+1)
    q[target] = dep & 1
    for j in others:
        if (dep >> (j+1)) & 1:
            q[target] ^= q[j]
    control_a, control_b = q[a],q[b]
    formal = 1 << nq
    q[target] ^= formal
    for p in region[1:-1]:
        op = p[0]
        if op in phases:
            continue
        wires = [int(w[1:]) for w in p[1:]]
        if op == 'X':
            q[wires[0]] ^= 1
        elif op == 'CX':
            q[wires[1]] ^= q[wires[0]]
        elif op == 'SWAP':
            i,j = wires
            q[i],q[j] = q[j],q[i]
        else:
            raise AssertionError(op)
    measured = int(region[-1][1][1:])
    survivors = [q[j] for j in range(nq) if j != measured]
    linear_mask = (1 << (nq-1))-1
    rows = [(row >> 1) & linear_mask for row in survivors]
    u = sum(bool(row & formal) << j for j,row in enumerate(survivors))
    result = classify(rows,u,control_a>>1,control_b>>1)
    result.update(entry_target=target, measured_wire=measured,
                  output_constant=sum((row&1) << j for j,row in enumerate(survivors)))
    return result


def main():
    output = Path('tmp/exp277/data_isometry.json')
    assert not output.exists(), 'Preserve existing audit; use a fresh output artifact'
    output.parent.mkdir(parents=True, exist_ok=True)
    assert hashlib.sha256(KMX.read_bytes()).hexdigest() == KMX_SHA
    pressure_bytes = PRESSURE.read_bytes()
    pressure = json.loads(pressure_bytes)
    assert pressure['source_kmx_sha256'] == KMX_SHA
    grouped = {}
    for run in pressure['runs']:
        for interval in run['full_rank_intervals']:
            if interval['active_toffolis'] != 1:
                continue
            key = (interval['start'],interval['stop'])
            grouped.setdefault(key,[]).append((run['measurement_pattern'],interval))
    lines = KMX.read_text().splitlines()
    rows = []
    for (start,stop), observations in sorted(grouped.items()):
        variants = {}
        for pattern,interval in observations:
            deps = interval['sampled_pre_entry_dependencies']
            assert interval['rank_before'] == 36 and len(deps) == 1
            variants.setdefault(deps[0],[]).append(pattern)
        for dep,patterns in variants.items():
            result = audit(lines,start,stop,dep)
            rows.append(dict(start_1based=start+1,stop_1based=stop+1,
                             patterns=patterns,sampled_dependency_mask=dep,**result))
    counts = Counter(row['status'] for row in rows)
    exclusions = Counter(row['reason'] for row in rows if row['status']=='excluded')
    report = dict(source_sha256=KMX_SHA,pressure_json_sha256=hashlib.sha256(pressure_bytes).hexdigest(),
                  distinct_static_regions=len(grouped),relation_variant_rows=len(rows),
                  pattern_interval_observations=sum(len(v) for v in grouped.values()),
                  counts=dict(counts),exclusion_reasons=dict(exclusions),
                  scope='Exact generic 35-coordinate data algebra conditional on sampled entry dependencies. No phase or all-domain entry-relation proof; no 35-qubit full-circuit claim.',
                  witnesses={status:[row for row in rows if row['status']==status][:4] for status in counts},
                  rows=rows)
    output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='rows'}))


if __name__ == '__main__':
    main()
