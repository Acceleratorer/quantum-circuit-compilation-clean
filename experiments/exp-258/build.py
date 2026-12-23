"""Integrate only verified public Chemistry/InvSqrt changes into the retained ZIP."""
import hashlib
import json
from pathlib import Path
import shutil
import sys
import zipfile


BASE='efc0bf917d6622fc22b2fc78d7d3db683e3e3e9bf03af07c58fe44797bc5d824'
INV='41ac27107e5494356d00fc8f5533ee6ef4729b0d3546183e10b5016c8806f18b'
NPZ='06e259ba9cfda30b26905149977e8ab8e0bf294247a00de488081d7c73e69e30'
CHEM='33ad559d7e4c59a28dc90c635fb397ad00c8838fafc43076fba5bb304013648b'


def digest(stream):
    h=hashlib.sha256();size=0
    for chunk in iter(lambda:stream.read(8*1024*1024),b''):
        h.update(chunk);size+=len(chunk)
    return h.hexdigest(),size


def file_hash(path):
    with Path(path).open('rb') as f:return digest(f)[0]


def receipt(path,key,identity,shots):
    r=json.loads(Path(path).read_text())
    assert r['status']=='PASS' and r[key]==identity and r['verified_shots']==shots
    return r


def build(base,source,chem_full,output):
    source=Path(source);chem_full=Path(chem_full);root=Path(output)
    assert not root.exists(),'Use a new output directory'
    assert file_hash(base)==BASE
    assert file_hash(source/'invsqrt.kmb')==INV and file_hash(source/'chem/submission.npz')==NPZ
    upstream=receipt(source/'invsqrt-validation.json','circuit_sha256',INV,200540928)
    all_x=receipt(source/'local_all_x_one_shot.json','circuit_sha256',INV,3133452)
    smoke=receipt(source/'local_smoke.json','circuit_sha256',INV,1254400)
    alternate=receipt(source/'local_smoke_alternate.json','circuit_sha256',INV,1254400)
    chemistry=receipt(chem_full,'submission_sha256',CHEM,78016)
    assert upstream['score']<60004.05626249892 and chemistry['score']<244110047.1322686
    assert file_hash(chem_full.parent/'submission.npz')==NPZ
    root.mkdir(parents=True);(root/'inputs').mkdir()
    shutil.copyfile(source/'invsqrt.kmb',root/'inputs/invsqrt.kmb')
    shutil.copyfile(source/'chem/submission.npz',root/'inputs/submission.npz')
    replacements={'invsqrt.kmb':root/'inputs/invsqrt.kmb','dfthcsos/submission.npz':root/'inputs/submission.npz'}
    rows=[]
    with zipfile.ZipFile(base) as original,zipfile.ZipFile(root/'submission.zip','w',compression=zipfile.ZIP_DEFLATED,compresslevel=1) as staged:
        names=original.namelist()
        assert len(names)==18 and len(set(names))==18 and set(replacements)<=set(names)
        for name in names:
            if name in replacements:
                with original.open(name) as f:old_hash,old_size=digest(f)
                data=replacements[name].read_bytes();new_hash=hashlib.sha256(data).hexdigest()
                staged.writestr(name,data)
            else:
                h=hashlib.sha256();old_size=0
                with original.open(name) as src,staged.open(name,'w',force_zip64=True) as dst:
                    for chunk in iter(lambda:src.read(8*1024*1024),b''):
                        h.update(chunk);old_size+=len(chunk);dst.write(chunk)
                old_hash=new_hash=h.hexdigest()
            rows.append(dict(name=name,source_sha256=old_hash,sha256=new_hash,changed=old_hash!=new_hash))
    assert {r['name'] for r in rows if r['changed']}==set(replacements)
    with zipfile.ZipFile(root/'submission.zip') as staged:
        assert staged.namelist()==names
        for row in rows:
            with staged.open(row['name']) as f:h,size=digest(f)
            assert h==row['sha256']
        for k in range(15):
            assert hashlib.sha256(staged.read(f'dfthcsos/angle_k_{k}.kmb')).hexdigest()==file_hash(chem_full.parent/f'angle_k_{k}.kmb')
    prediction=33.65717*((60004.05626249892/upstream['score'])*(244110047.1322686/chemistry['score']))**(1/3)
    report=dict(source='https://www.kaggle.com/code/varianceofx/vqcc-borrowed-carry-seven-controls-refit',
                license='Apache-2.0',base_archive_sha256=BASE,archive_sha256=file_hash(root/'submission.zip'),
                member_count=18,unchanged_members=16,members=rows,crc_checked_by_full_streaming=True,
                invsqrt_provenance=dict(upstream_full_shots=upstream['verified_shots'],
                                       own_all_x_shots=all_x['verified_shots'],own_all_x_shots_per_x=1,
                                       own_limited_domain_shots_each=smoke['verified_shots'],limited_domain_max_x=19600,
                                       own_alternate_limited_shots=alternate['verified_shots'],
                                       own_full_64_shots_per_x_receipt=False,full_cost_source='upstream full receipt'),
                own_chemistry_full_shots=chemistry['verified_shots'],
                predicted_from_displayed_incumbent=prediction,prediction_is_not_kaggle_score=True)
    (root/'archive_audit.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='members'}),flush=True)
    return report


if __name__=='__main__':build(*sys.argv[1:])
