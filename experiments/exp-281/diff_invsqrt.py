"""Read-only source/count comparison of the two independently verified InvSqrt files."""
from collections import Counter
import difflib
import hashlib
import io
import json
from pathlib import Path
import sys

import kickmix as km
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'exp-257'))
from features import trace


def main():
    root = Path('tmp/exp281')
    assert not (root / 'summary.json').exists()
    root.mkdir(exist_ok=True)
    inputs = [('tmp/exp258/inputs/invsqrt.kmb', '41ac27107e5494356d00fc8f5533ee6ef4729b0d3546183e10b5016c8806f18b'),
              ('tmp/exp279/inputs/invsqrt.kmb', '2dc42c7a14a29cb806efc456e1f0eee5ce9c2dc44d1471572c69fbb2ca1781a2')]
    sources = []
    for path, expected in inputs:
        raw = Path(path).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == expected
        circuit = km.Circuit.from_file(path, format='kmb')
        stream = io.BytesIO()
        circuit.to_file(stream, format='kmx')
        text = stream.getvalue().decode()
        lines = text.splitlines()
        counts = Counter(line.split()[0] for line in lines)
        toffolis = [(i + 1, line) for i, line in enumerate(lines) if line.split()[0] in ('CCX', 'CCZ', 'CSWAP')]
        assert len(toffolis) == circuit.operation_statistics().num_toffoli_like == 1621
        histories = []
        for pattern in (0, 1):
            active = []
            def observe(line, op, q):
                if op in ('CCX', 'CCZ', 'CSWAP'):
                    active.append(line + 1)
            trace(text, np.array([1, 484, 3133452], dtype=np.uint64), outcome=pattern, observer=observe)
            histories.append(dict(fixed_measurement_pattern=pattern, active_toffolis=len(active)))
        sources.append(dict(kmb_sha256=expected, kmx_sha256=hashlib.sha256(stream.getvalue()).hexdigest(),
                            operation_counts=dict(counts), histories=histories,
                            toffolis=toffolis, lines=lines))
    old, new = sources
    regions = [dict(kind=tag, old_zero_based=[i, j], new_zero_based=[a, b])
               for tag, i, j, a, b in difflib.SequenceMatcher(None, old['lines'], new['lines'], autojunk=True).get_opcodes()
               if tag != 'equal']
    tdiff = []
    for tag, i, j, a, b in difflib.SequenceMatcher(None, [l for _, l in old['toffolis']],
                                                [l for _, l in new['toffolis']], autojunk=False).get_opcodes():
        if tag != 'equal':
            tdiff.append(dict(kind=tag, old_instructions=old['toffolis'][i:j], new_instructions=new['toffolis'][a:b]))
    rotations_equal = ([l for l in old['lines'] if l.startswith('Z_POW ')] ==
                       [l for l in new['lines'] if l.startswith('Z_POW ')])
    report = dict(sources=[{k: v for k, v in s.items() if k not in ('lines', 'toffolis')} for s in sources],
                  operation_count_changes={k: new['operation_counts'].get(k, 0) - old['operation_counts'].get(k, 0)
                                           for k in old['operation_counts'].keys() | new['operation_counts'].keys()
                                           if old['operation_counts'].get(k, 0) != new['operation_counts'].get(k, 0)},
                  text_diff_regions=regions, toffoli_sequence_replacements=tdiff,
                  ordered_Z_POW_instructions_identical=rotations_equal,
                  scope='Text/static-count and two fixed-history comparisons; no equivalence proof or hybrid circuit')
    (root / 'summary.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({k: v for k, v in report.items() if k not in ('sources', 'text_diff_regions', 'toffoli_sequence_replacements')}))


if __name__ == '__main__':
    main()
