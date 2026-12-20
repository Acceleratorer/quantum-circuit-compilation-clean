"""Run the full official chemistry verifier on the audited public archive."""
import hashlib
import json
from pathlib import Path
import sys
import zipfile


def run(archive,audit_path,verifier_dir,output):
    audit = json.loads(Path(audit_path).read_text())
    with open(archive,'rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()==audit['archive_sha256']
    assert audit['improves'] and len(audit['changed'])==1
    root = Path(output)
    family = root/'dfthcsos'
    family.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(archive) as z:
        for name in ['submission.npz']+[f'angle_k_{k}.kmb' for k in range(15)]:
            (family/name).write_bytes(z.read('dfthcsos/'+name))
    sys.path.insert(0,verifier_dir)
    import verify
    report = verify.verify(family)
    (root/'full.json').write_text(json.dumps(report,indent=2))
    assert report['status']=='PASS'
    assert report['score']<audit['baseline_cost']
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    run(*sys.argv[1:])
