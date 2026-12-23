"""Submit the verified exp-324 portfolio after Kaggle's daily quota resets."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile

from kaggle.api.kaggle_api_extended import KaggleApi

ARCHIVE = 'tmp/exp327/candidate/submission.zip'
ARCHIVE_SHA = '031cf377226ac23a7536495d132e71ebb6a3764d42f83a062aea41f440b30cf4'
INV_SHA = '064a11bfb481ac0cfb3edc58b718b83d3b5194c1b5b1aaff5d2207570f2d6beb'


def preflight(path):
    path = Path(path)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == ARCHIVE_SHA
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        assert len(names) == len(set(names)) == 18 and 'invsqrt.kmb' in names
        assert hashlib.sha256(archive.read('invsqrt.kmb')).hexdigest() == INV_SHA
    return dict(archive_sha256=ARCHIVE_SHA, invsqrt_sha256=INV_SHA,
                member_count=18, changed_members=['invsqrt.kmb'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--execute', action='store_true', help='Perform the Kaggle upload')
    parser.add_argument('--path', default=ARCHIVE)
    args = parser.parse_args()
    audit = preflight(args.path)
    if not args.execute:
        print(json.dumps(dict(status='READY', **audit), indent=2)); return
    api = KaggleApi(); api.authenticate()
    result = api.competition_submit(args.path,
        'exp327 verified public 33.93702 InvSqrt + incumbent Chemistry',
        'google-verifiable-quantum-circuit-compilation', quiet=True)
    print(json.dumps(dict(status='SUBMITTED', message=getattr(result, 'message', None), **audit), indent=2))


if __name__ == '__main__': main()
