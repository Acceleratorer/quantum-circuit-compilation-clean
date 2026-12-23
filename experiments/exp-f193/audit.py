"""Compare ANGLE_k on alternate word inputs with its required XOR delta."""
from importlib import import_module
from pathlib import Path
import json
import sys

import kickmix as km
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
loader = import_module('experiments.exp-f191.search')


def word(q, i):
    return sum(((v >> i) & 1) << j for j, v in enumerate(q[11:46]))


def check(rows, address, initial):
    sim = km.Simulator(batch_size=64, counting_operations=False, debug_print=False, seed=193)
    sim.clear_for_shot()
    wires = km.array([km.q(j) for j in range(128)])
    value = address | (initial << 11)
    sim.write_across_shots(wires, np.array([[bool(value >> j & 1)]*64 for j in range(128)]))
    sim.do(km.Circuit('\n'.join(rows)))
    q = sim.read_across_shots(wires)
    assert np.all(q == q[:, :1])
    result = sum(int(v) << j for j, v in enumerate(q[:, 0]))
    return dict(output=result >> 11 & ((1 << 35)-1), clean=(result >> 46 == 0),
                restored=(result & 2047) == address,
                phase_flips=int(sim.read_phase_flipped_across_shots().sum()))


def audit(rows, paired):
    n, mask = loader.N, loader.MASK
    repeat = sum(1 << (j*n) for j in range(36))
    q = [(v & mask)*repeat for v in paired[:11]] + [mask << ((j+1)*n) for j in range(35)] + [0]*82
    actual = loader.apply(rows, q, mask*repeat)
    diff = 0
    for j in range(11, 46):
        delta = (paired[j] & mask) ^ (paired[j] >> n)
        diff |= actual[j] ^ q[j] ^ (delta*repeat)
    result = dict(disagreements=diff.bit_count())
    if diff:
        bit = (diff & -diff).bit_length()-1
        block, address = divmod(bit, n)
        initial = word(q, bit)
        prior = word(paired, address)
        reference = check(rows, address, prior)
        alternate = check(rows, address, initial)
        expected = initial ^ prior ^ reference['output']
        assert reference['output'] == word(paired, address+n)
        assert alternate['output'] == word(actual, bit) != expected
        result.update(address=address, block=block, initial=initial, prior=prior,
                      reference=reference, expected=expected, alternate=alternate)
    return result


if __name__ == '__main__':
    family = loader.load()
    results = []
    for j, (rows, paired) in enumerate(zip(family, loader.paired_states(family))):
        r = audit(rows, paired)
        results.append(dict(loader=j, **r))
        print(j, r['disagreements'], flush=True)
    (HERE / 'results.json').write_text(json.dumps(results, indent=2)+'\n')
