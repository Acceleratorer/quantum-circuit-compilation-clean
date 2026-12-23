"""Exhaust the classical guards on the six unseen CCX sites in exp-f188."""
import itertools
import json
from pathlib import Path

import kickmix as km

HERE = Path(__file__).resolve().parent
KEYS = {88, 100, 111, 232, 577, 631, 633, 655}


def trace(rows, outcomes):
    bits = dict.fromkeys(KEYS, 0)
    stack = [True]
    for i, row in enumerate(rows, 1):
        if i == 16257 and bits[232]:
            # b232 is unchanged until the inversion immediately before the outer guard.
            assert not any(r.startswith(('BIT_INVERT b232', 'HMR ')) and ' b232' in r
                           for r in rows[16256:20265])
            assert rows[20265:20267] == ['BIT_INVERT b232', 'PUSH_CONDITION if b232']
            return False
        t = row.split()
        if t[0] == 'PUSH_CONDITION':
            cond = bits.get(int(t[-1][1:]))
            stack.append(False if stack[-1] is False or cond == 0 else
                         None if stack[-1] is None or cond is None else True)
        elif t[0] == 'POP_CONDITION':
            stack.pop()
        elif t[0] in ('BIT_INVERT', 'HMR'):
            key = int(t[1 if t[0] == 'BIT_INVERT' else 2][1:])
            if key not in KEYS or stack[-1] is False:
                continue
            assert stack[-1] is True, (i, row)
            if 'if' in t and not bits[int(t[-1][1:])]:
                continue
            if t[0] == 'HMR':
                bits[key] = outcomes[i]
            else:
                bits[key] ^= 1
        if i == 23264:
            assert row == 'PUSH_CONDITION if b655'
            return stack[-1]
    raise ValueError('missing guard')


if __name__ == '__main__':
    rows = str(km.Circuit.from_file(HERE.parent / 'exp-f188/out/invsqrt.kmb', format='kmb')).splitlines()
    sites = json.loads((HERE / 'results.json').read_text())['unseen']
    level = 0
    for end, row in enumerate(rows[23263:], 23264):
        level += int(row.startswith('PUSH_CONDITION')) - int(row == 'POP_CONDITION')
        if not level:
            break
    assert all(23264 < i < end for i in sites)
    measurements = [7931, 8001, 8156, 8334, 21022]
    for values in itertools.product((0, 1), repeat=len(measurements)):
        assert trace(rows, dict(zip(measurements, values))) is False
    print('Unreachable guard on all 32 assignments', 23264, end)
