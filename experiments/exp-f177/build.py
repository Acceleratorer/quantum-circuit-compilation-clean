"""Modify Atakan Aldemir V6 (Apache-2.0) by guarding five zero-carry T gates."""
import hashlib
from pathlib import Path

import kickmix

HERE = Path(__file__).resolve().parent
V6 = HERE.parents[1] / 'tmp/v6.kmb'
SHA = '5091a7c4db40bbcc553773503e8f5bab0498a99d95124fd73b14287022051883'


def guard_carries(lines):
    start = lines.index('HMR q34 b1779')
    stop = lines.index('HMR q34 b1576')
    output = lines[:start + 1]
    stack = []
    guard = None
    count = 0
    for line in lines[start + 1:stop + 1]:
        code, _, cond = line.partition(' if ')
        op, *args = code.split()
        if op == 'PUSH_CONDITION':
            stack.append(cond)
        elif op == 'POP_CONDITION':
            stack.pop()
        if guard and op in ('HMR', 'BIT_INVERT') and args[-1] == guard:
            raise ValueError('carry predicate changed before reset')
        if 'q34' in args:
            if op == 'HMR':
                if not guard or stack != [guard] or cond:
                    raise ValueError('reset predicate differs from write')
                guard = None
            elif op in ('CX', 'CCX'):
                if args[-1] == 'q34':
                    if not cond or (guard and cond != guard):
                        raise ValueError('unguarded or mixed carry writes')
                    guard = cond
            elif line == 'Z_POW q34 0.25 if b2124':
                if not guard or stack:
                    raise ValueError('unexpected rotation scope')
                output.extend([f'PUSH_CONDITION if {guard}', line, 'POP_CONDITION'])
                count += 1
                continue
            elif op not in ('CZ', 'Z'):
                raise ValueError(line)
        output.append(line)
    if count != 5 or guard:
        raise ValueError('unexpected carry sites')
    return output + lines[stop + 1:]


if __name__ == '__main__':
    if hashlib.sha256(V6.read_bytes()).hexdigest() != SHA:
        raise ValueError('unexpected V6 source')
    out = HERE / 'out'
    out.mkdir(exist_ok=True)
    source = out / 'source.kmx'
    kickmix.Circuit.from_file(str(V6)).to_file(str(source))
    path = out / 'guarded.kmx'
    path.write_text('\n'.join(guard_carries(source.read_text().splitlines())) + '\n')
    kickmix.Circuit.from_file(str(path)).to_file(str(out / 'invsqrt.kmb'))
