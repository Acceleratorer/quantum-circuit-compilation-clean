"""Check scan coverage and calculate feasible DQI targets from full receipts."""
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
OUT = HERE / 'out'


def targets(receipt, portfolio):
    floor = receipt['degree'] * receipt['n']
    q = receipt['num_qubits']
    rep = receipt['repetition_factor']
    mean = receipt['toffoli_count']
    tie = portfolio['single_task_tie_costs']['dqi']
    rows = []
    for width in range(floor, q + 1, 10):
        max_mean = tie / (rep * width**2)
        rows.append(dict(width=width, max_mean_at_tie=max_mean,
                         required_mean_drop=1 - max_mean / mean,
                         gm_at_fixed_mean=portfolio['projected_gm'] * (q / width)**(2/3)))
    return rows


def main():
    receipt = json.loads((HERE.parent / 'exp-f182/dqi.json').read_text())
    portfolio = json.loads((HERE.parent / 'exp-f183/results.json').read_text())
    assert portfolio['hashes']['dqi'] == receipt['circuit_sha256']
    prefix = receipt['degree'] * receipt['n']
    wires = (OUT / 'inputs.txt').read_text().split()
    assert set(wires) == {f'q{i}' for i in range(prefix)}
    width = receipt['num_qubits']
    scan = json.loads(subprocess.check_output([OUT / 'scan.exe', OUT / 'm15.kmx',
                                               str(prefix), str(width)]))
    declarations = (receipt['m'] + receipt['n']) * (receipt['degree'] + 1)
    assert scan['lines'] == receipt['num_ops'] + declarations == sum(scan['histogram'])
    assert scan['nonlinear'] == receipt['max_toffoli_count']
    result = dict(circuit_sha256=receipt['circuit_sha256'], reserved=prefix, scan=scan,
                  width_saved=width-prefix-scan['peak_scratch'],
                  target_gm=portfolio['public_snapshot'], thresholds=targets(receipt, portfolio))
    (HERE / 'results.json').write_text(json.dumps(result, indent=2) + '\n')
    print(result['thresholds'])


if __name__ == '__main__':
    main()
