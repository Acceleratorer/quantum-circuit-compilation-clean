"""Reapply established exact InvSqrt templates to the new bb1ada0b source."""
from pathlib import Path
import hashlib
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'exp-255'))
from merge import run

SOURCE='bb1ada0be6aba3b8a9d0e46f0378a7fd3b7a08632ccd810533e140f3e5f9f61c'


def main():
    source=Path('tmp/exp302/inputs/invsqrt.kmb')
    assert hashlib.sha256(source.read_bytes()).hexdigest()==SOURCE
    root=Path('tmp/exp303')
    run(source,root)
    summary=json.loads((root/'summary.json').read_text())
    summary.update(helper_sha256={str(p.name):hashlib.sha256(p.read_bytes()).hexdigest()
                                  for p in (HERE.parent/'exp-254/cancel.py',HERE.parent/'exp-255/merge.py')},
                   parent_provenance='exp302 Maoxin public Apache-2.0 InvSqrt, candidate verification separate',
                   scope='Existing algebraic full-unitary templates on a new source hash. Static screen only; '
                         'parent native receipts do not validate a rewritten hash. No archive or submission.')
    (root/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')


if __name__=='__main__':main()
