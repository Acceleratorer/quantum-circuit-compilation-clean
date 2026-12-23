"""Package an independently screened candidate for authoritative Kaggle scoring.

Local full checks remain pending. This path never manufactures full receipts.
"""
from copy import copy
import json
from pathlib import Path
import zipfile

from build_best import validate_limited,read,INV,BASE,BASE_COST,file_hash
from build import stream_hash


def main():
    validation=validate_limited()
    root=Path('tmp/exp308/server_candidate');root.mkdir(parents=True,exist_ok=False)
    output=root/'submission.zip';before={};after={}
    raw=Path('tmp/exp306/wellkilo_v11/invsqrt.kmb').read_bytes()
    assert file_hash('tmp/exp287/submission.zip')==BASE
    with zipfile.ZipFile('tmp/exp287/submission.zip') as source:
        names=source.namelist();assert len(names)==len(set(names))==18 and 'invsqrt.kmb' in names
        with zipfile.ZipFile(output,'x') as target:
            for item in source.infolist():
                assert not item.is_dir()
                with source.open(item) as stream:before[item.filename]=stream_hash(stream)
                metadata=copy(item);metadata.extra=b''
                if item.filename=='invsqrt.kmb':
                    metadata.file_size=len(raw);target.writestr(metadata,raw)
                else:
                    # Opaque byte-preserving interoperability; no other circuit is parsed.
                    with source.open(item) as stream,target.open(metadata,'w',force_zip64=item.file_size>2**31) as sink:
                        while chunk:=stream.read(1<<20):sink.write(chunk)
    with zipfile.ZipFile(output) as result:
        assert result.namelist()==names
        for name in names:
            with result.open(name) as stream:after[name]=stream_hash(stream)
    assert [name for name in names if before[name]!=after[name]]==['invsqrt.kmb']
    assert after['invsqrt.kmb']==INV
    measured=read('tmp/exp306/wellkilo_v11/all_x_one_shot.json')['score']
    audit={**validation,'archive_sha256':file_hash(output),'baseline_archive_sha256':BASE,
           'member_count':18,'changed_members':['invsqrt.kmb'],'unchanged_member_count':17,
           'crc_checked_by_streaming':True,'member_hashes':after,
           'local_full_verification_complete':False,'full_local_receipts_used':False,
           'validation_status':'awaiting_authoritative_Kaggle_score','baseline_displayed_score':33.68499,
           'cost_from_local_all_x_one_shot':measured,
           'projected_score_from_one_shot_estimate':33.68499*(BASE_COST/measured)**(1/3),
           'projection_is_not_Kaggle_score':True}
    (root/'archive_audit.json').write_text(json.dumps(audit,indent=2)+'\n')
    print(json.dumps({k:v for k,v in audit.items() if k!='member_hashes'},indent=2))


if __name__=='__main__':main()
