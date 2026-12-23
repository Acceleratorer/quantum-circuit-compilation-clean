"""Compare only Chemistry payloads from already staged, SHA-pinned archives."""
import hashlib
from io import BytesIO
import json
from pathlib import Path
import zipfile

import kickmix as km
import numpy as np

SOURCES = [
    ('current', 'tmp/exp315/download/60321813.raw', 'a25129df0132db72577ddbba416e45feb334d6022e93fb86030b8b964d229179'),
    ('alex', 'tmp/exp317_refresh/alex/000_submission.zip', 'c61fb7d1d58ed9ee58f9e8c8ae6d2f33f774ca989ac7e6ce3ffb9988548c43ad'),
    ('kozy', 'tmp/exp317_refresh/kozy_phase/000_submission.zip', '93b1c287cf0a91e610ab92dcfe229025d4d33923f370004cb468536a05437beb'),
    ('team60327337', 'tmp/exp318_team_submission/download/60327337.raw', 'e0fdbd99df3a18702b2385d54287cbc7deb99ee7e099cec407714d2303189f9b'),
]
BASE_NPZ = '06e259ba9cfda30b26905149977e8ab8e0bf294247a00de488081d7c73e69e30'


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def main():
    root = Path('tmp/exp320')
    root.mkdir(exist_ok=False)
    baseline = Path('tmp/exp258/inputs/submission.npz')
    assert sha(baseline) == BASE_NPZ
    with np.load(baseline, allow_pickle=False) as data:
        arrays = {key: data[key] for key in ('U', 'W', 'H2_I', 'H1_I', 'Hsym_lower', 'tree_edges', 'angle_words')}
    retained = json.loads(Path('tmp/exp308/server_candidate/archive_audit.json').read_text())
    report = dict(status='running', retained_npz_sha256=BASE_NPZ, sources=[],
        scope='Only Chemistry NPZ and 15 named Chemistry loaders opened; static comparisons are not native validation.')
    for label, name, expected in SOURCES:
        archive = Path(name)
        assert sha(archive) == expected
        directory = root/label
        directory.mkdir()
        with zipfile.ZipFile(archive) as z:
            member = z.getinfo('dfthcsos/submission.npz')
            assert member.file_size < 100_000_000
            raw = z.read(member)
            (directory/'submission.npz').write_bytes(raw)
            changes = {}
            with np.load(BytesIO(raw), allow_pickle=False) as data:
                for key, base in arrays.items():
                    value = data[key]
                    changes[key] = dict(shape=list(value.shape), dtype=str(value.dtype),
                                       equals_retained=bool(np.array_equal(value, base)))
            loaders = []
            for slot in range(15):
                member_name = f'dfthcsos/angle_k_{slot}.kmb'
                assert z.getinfo(member_name).file_size < 10_000_000
                payload = z.read(member_name)
                path = directory/f'angle_k_{slot}.kmb'
                path.write_bytes(payload)
                digest = hashlib.sha256(payload).hexdigest()
                circuit = km.Circuit.from_file(path, format='kmb')
                loaders.append(dict(slot=slot, sha256=digest,
                    matches_retained=digest == retained['member_hashes'][member_name],
                    qubits=circuit.num_qubits,
                    static_toffoli=int(circuit.operation_statistics().num_toffoli_like)))
        row = dict(label=label, archive_sha256=expected, npz_sha256=hashlib.sha256(raw).hexdigest(),
            arrays=changes, loaders=loaders,
            all_loaders_match_retained=all(item['matches_retained'] for item in loaders),
            total_static_loader_toffoli=sum(item['static_toffoli'] for item in loaders))
        report['sources'].append(row)
        (root/'inventory.json').write_text(json.dumps(report, indent=2)+'\n')
        print(json.dumps({key:value for key,value in row.items() if key not in ('arrays','loaders')}), flush=True)
    report['status'] = 'complete'
    (root/'inventory.json').write_text(json.dumps(report, indent=2)+'\n')


if __name__ == '__main__':
    main()
