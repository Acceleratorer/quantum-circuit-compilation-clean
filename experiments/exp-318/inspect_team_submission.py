"""Inspect only the numerical member of the already completed team submission."""
import hashlib
import json
from pathlib import Path
import sys
import zipfile

from kaggle.api.kaggle_api_extended import KaggleApi

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'exp-317'))
from public_outputs import inspect_invsqrt


def main():
    root = Path('tmp/exp318_team_submission')
    root.mkdir(exist_ok=False)
    downloads = root/'download'
    downloads.mkdir()
    api = KaggleApi()
    api.authenticate()
    try:
        api.competition_download_submission(60327337, path=str(downloads), quiet=True)
    except Exception as error:
        raise RuntimeError(f'Submission download failed ({type(error).__name__}); endpoint details omitted') from None
    files = [path for path in downloads.iterdir() if path.is_file()]
    assert len(files) == 1 and zipfile.is_zipfile(files[0])
    archive = files[0]
    member = inspect_invsqrt(archive, root/'invsqrt.kmb')
    assert member['status'] == 'numerical_member_inspected'
    with archive.open('rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    report = dict(submission_ref='60327337', observed_complete_score='33.54929',
                  archive_sha256=digest, downloaded_filename=archive.name,
                  scope='Exact numerical InvSqrt member only; other-family payloads and submission description not read',
                  **member)
    (root/'identity.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report), flush=True)


if __name__ == '__main__':
    main()
