"""Fetch selected public output artifacts and inspect only numerical InvSqrt."""
from datetime import datetime, timezone
import argparse
import hashlib
import io
import json
from pathlib import Path
import zipfile

import kickmix as km
from kaggle.api.kaggle_api_extended import KaggleApi, ApiListKernelSessionOutputRequest
import requests

SOURCES = {
    'alex': 'alexchilton/33-89-lb-which-circuits-survive-private-salt',
    'kozy_phase': 'kozykappa/vqcc-33-87811-lb-adaptive-phase-refinement',
    'areeb': 'areebbb/qai-hidden-costs-of-quantum-circuits-33-88501',
    'areeb_top': 'areebbb/qai-hidden-costs-of-quantum-circuits-33-91788',
}
CURRENT = '469dd662a7d2662da7f806f0dc5a5ad8ed24f79ff3118f3f921f7f257f6b513b'


def selected_name(name):
    normalized = name.replace('\\', '/')
    base = normalized.rsplit('/', 1)[-1]
    return base if base in ('invsqrt.kmb', 'submission.zip') else None


def download(url, path):
    partial = path.with_suffix(path.suffix+'.part')
    try:
        with requests.get(url, stream=True, timeout=300) as response:
            if response.status_code != 200:
                raise RuntimeError(f'Output download failed with HTTP {response.status_code}')
            size = 0
            with partial.open('xb') as stream:
                for chunk in response.iter_content(1024*1024):
                    size += len(chunk)
                    if size > 200_000_000:
                        raise RuntimeError('Selected output exceeds the 200 MB local staging limit')
                    stream.write(chunk)
    except requests.RequestException:
        raise RuntimeError('Output download transport failed; URL omitted') from None
    partial.replace(path)


def inspect_invsqrt(path, destination):
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as archive:
            items = [item for item in archive.infolist() if item.filename == 'invsqrt.kmb']
            if not items:
                return dict(status='no_exact_invsqrt_member')
            assert len(items) == 1 and items[0].file_size < 10_000_000
            raw = archive.read(items[0])
    else:
        raw = path.read_bytes()
        assert len(raw) < 10_000_000
    digest = hashlib.sha256(raw).hexdigest()
    destination.write_bytes(raw)
    circuit = km.Circuit.from_file(io.BytesIO(raw), format='kmb')
    stats = circuit.operation_statistics()
    return dict(status='numerical_member_inspected', invsqrt_sha256=digest,
                matches_current=digest == CURRENT, qubits=circuit.num_qubits,
                static_toffoli=int(stats.num_toffoli_like),
                static_rotations=int(stats.num_z_pow(min_clifford_hierarchy_level=4)),
                native_verified_here=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path('tmp/exp317'))
    args = parser.parse_args()
    root = args.output
    root.mkdir(exist_ok=False)
    api = KaggleApi()
    api.authenticate()
    report = dict(observed_utc=datetime.now(timezone.utc).isoformat(), sources=[],
                  scope='Output metadata and exact InvSqrt payload only; notebook code, logs and other-family members not read. Public titles are not component scores.')

    def save():
        (root/'inventory.json').write_text(json.dumps(report, indent=2)+'\n')

    save()
    for label, notebook in SOURCES.items():
        status = str(api.kernels_status(notebook).status)
        row = dict(label=label, notebook=notebook, worker_status=status, file_count=0,
                   all_pages_read=False, artifacts=[])
        report['sources'].append(row)
        save()
        if status != 'KernelWorkerStatus.COMPLETE':
            row['skipped_reason'] = 'worker_not_complete'
            save()
            print(json.dumps(row), flush=True)
            continue
        folder = root/label
        folder.mkdir()
        owner, slug = notebook.split('/')
        token = None
        seen = set()
        with api.build_kaggle_client() as client:
            while True:
                request = ApiListKernelSessionOutputRequest()
                request.user_name = owner
                request.kernel_slug = slug
                api._set_paging(request, 200, token)
                response = client.kernels.kernels_api_client.list_kernel_session_output(request)
                for item in response.files or []:
                    row['file_count'] += 1
                    base = selected_name(item.file_name)
                    if base is None:
                        continue
                    index = len(row['artifacts'])
                    target = folder/f'{index:03}_{base}'
                    download(item.url, target)
                    payload = inspect_invsqrt(target, folder/f'{index:03}_invsqrt.kmb')
                    row['artifacts'].append(dict(output_name=item.file_name,
                        staged_path=str(target), output_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
                        **payload))
                    save()
                token = response.next_page_token
                if not token:
                    break
                assert token not in seen, 'Repeated output pagination token'
                seen.add(token)
        row['all_pages_read'] = True
        save()
        print(json.dumps(row), flush=True)


if __name__ == '__main__':
    main()
