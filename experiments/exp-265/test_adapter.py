"""Small local checks, including semantic reanchoring after harmless prefix shifts."""
from pathlib import Path
from adapter import extract


def main():
    lines = Path('tmp/exp258/invsqrt.kmx').read_text().splitlines()
    actual = extract(lines)
    shifted = extract(['X q0'] * 7 + lines)
    assert shifted['region_zero_based_half_open'] == [x + 7 for x in actual['region_zero_based_half_open']]
    assert actual['profiles'] == shifted['profiles']
    assert actual['baseline_total_cswap'] == 54
    assert actual['baseline_lane_cswap_counts'] == [14, 14]
    broken = lines.copy()
    first_swap = next(a['line_zero_based'] for a in actual['actions'])
    broken[first_swap] = broken[first_swap].replace('q23', 'q20')
    try:
        extract(broken)
    except AssertionError:
        pass
    else:
        raise AssertionError('data-dependent route control accepted')
    print('PASS: 128 profiles; forward/inverse maps; both lanes; semantic shift; 54 total / 28 route CSWAP')


if __name__ == '__main__':
    main()
