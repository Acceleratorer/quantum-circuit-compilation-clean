"""Selectively compare benign Chemistry payloads in the two new public ZIPs."""
import hashlib
from io import BytesIO
import json
from pathlib import Path
import zipfile

import kickmix as km
import numpy as np

SOURCES=[('kozy_q33','kozykappa/vqcc-q33-delayed-phase-lean-chemistry','e330bfc413aa9cd5001ad458509b2fb8b98697f0514cc500de30185c35ca1e71'),
         ('wellkilo_v11','wellkilo/lb-33-82498-vqcc-v11-inverse-square-root','6bd03794a60f8943fa0c405b73daf65795ad71ccb4dc362432397b056cab96f0')]
BASE_NPZ='06e259ba9cfda30b26905149977e8ab8e0bf294247a00de488081d7c73e69e30'


def main():
    root=Path('tmp/exp309');root.mkdir(exist_ok=False)
    baseline=Path('tmp/exp258/inputs/submission.npz')
    assert hashlib.sha256(baseline.read_bytes()).hexdigest()==BASE_NPZ
    with np.load(baseline,allow_pickle=False) as z:
        arrays={key:z[key] for key in ['U','W','H2_I','H1_I','Hsym_lower','tree_edges','angle_words']}
    report=dict(status='running',scope='Chemistry members only; static resource/data comparison is not a native cost or verification.',
                baseline_npz_sha256=BASE_NPZ,baseline_loader_toffoli_sum=3220,sources=[])
    for label,slug,sha in SOURCES:
        path=Path('tmp/public_safe_refresh/20261222_pm')/label/'submission.zip'
        with path.open('rb') as stream:assert hashlib.file_digest(stream,'sha256').hexdigest()==sha
        dest=root/label;dest.mkdir()
        with zipfile.ZipFile(path) as z:
            raw=z.read('dfthcsos/submission.npz');(dest/'submission.npz').write_bytes(raw)
            changes={}
            with np.load(BytesIO(raw),allow_pickle=False) as data:
                for key,base in arrays.items():
                    value=data[key]
                    changes[key]=dict(shape=list(value.shape),dtype=str(value.dtype),equals_incumbent=bool(np.array_equal(value,base)))
            loaders=[]
            for slot in range(15):
                raw_circuit=z.read(f'dfthcsos/angle_k_{slot}.kmb')
                target=dest/f'angle_k_{slot}.kmb';target.write_bytes(raw_circuit)
                circuit=km.Circuit.from_file(target,format='kmb')
                loaders.append(dict(slot=slot,sha256=hashlib.sha256(raw_circuit).hexdigest(),
                                    static_toffoli=int(circuit.operation_statistics().num_toffoli_like),qubits=int(circuit.num_qubits)))
        report['sources'].append(dict(notebook=slug,source_archive_sha256=sha,npz_sha256=hashlib.sha256(raw).hexdigest(),
                                      arrays=changes,loaders=loaders,total_static_loader_toffoli=sum(r['static_toffoli'] for r in loaders),
                                      native_verified=False,adopted=False))
        (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
        print(json.dumps({k:v for k,v in report['sources'][-1].items() if k not in ('arrays','loaders')}),flush=True)
    report['status']='complete'
    (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':main()
