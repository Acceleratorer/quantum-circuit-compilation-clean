"""Submit the verified exp-324 portfolio after Kaggle's daily quota resets."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile

from kaggle.api.kaggle_api_extended import KaggleApi

ARCHIVE = 'tmp/exp328/candidate/submission.zip'
ARCHIVE_SHA = '939a839a227ccbac8f2136c6383c3fc1f389289948f04e6eac93f7591c1efd2d'
INV_SHA = '064a11bfb481ac0cfb3edc58b718b83d3b5194c1b5b1aaff5d2207570f2d6beb'


def preflight(path):
    path = Path(path)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == ARCHIVE_SHA
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        assert len(names) == len(set(names)) == 18 and 'invsqrt.kmb' in names
        assert hashlib.sha256(archive.read('invsqrt.kmb')).hexdigest() == INV_SHA
    return dict(archive_sha256=ARCHIVE_SHA, invsqrt_sha256=INV_SHA,
                member_count=18, changed_members=['dfthcsos/angle_k_0.kmb','dfthcsos/angle_k_1.kmb','dfthcsos/angle_k_7.kmb','invsqrt.kmb'])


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
        'exp328 verified InvSqrt + public Chemistry loader mix',
        'google-verifiable-quantum-circuit-compilation', quiet=True)
    print(json.dumps(dict(status='SUBMITTED', message=getattr(result, 'message', None), **audit), indent=2))


if __name__ == '__main__': main()
