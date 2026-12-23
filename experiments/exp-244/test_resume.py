"""Check completed checkpoint reuse and rejection without metadata mutation."""
import json
from pathlib import Path
import sys
from seeds import run


def check(archive,kit,output):
    path = Path(output)/'summary.json'
    before = path.read_bytes()
    report = json.loads(before)
    assert report['status']=='complete'
    settings = dict(seeds=tuple(report['seeds']),effort=report['effort'],low_bits=report['low_bits'])
    run(archive,kit,output,**settings)
    assert path.read_bytes()==before
    settings['seeds'] += (max(settings['seeds'])+1,)
    try:
        run(archive,kit,output,**settings)
    except AssertionError as exc:
        assert 'checkpoint mismatch' in str(exc)
    else:
        raise AssertionError('changed compiler configuration was accepted')
    assert path.read_bytes()==before
    print('PASS: completed checkpoint reuse and mismatch rejection without metadata changes')


if __name__=='__main__': check(*sys.argv[1:])
