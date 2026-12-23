"""Submit the verified exp-324 portfolio after Kaggle's daily quota resets."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile

from kaggle.api.kaggle_api_extended import KaggleApi

ARCHIVE = 'tmp/exp324/candidate/submission.zip'
ARCHIVE_SHA = '5249ee033816b75566cdfc66b23a216481ba970daeb712de440cc301eb929c9e'
INV_SHA = 'f242c80292c007638618799191bfb8e65c37cb71a0f6ef260f69d51f8d13c660'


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
        'exp324 verified 33.91788 InvSqrt full-domain PASS',
        'google-verifiable-quantum-circuit-compilation', quiet=True)
    print(json.dumps(dict(status='SUBMITTED', message=getattr(result, 'message', None), **audit), indent=2))


if __name__ == '__main__': main()
