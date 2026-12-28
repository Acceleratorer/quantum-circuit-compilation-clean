import json,zipfile,hashlib,re,pathlib
sha=lambda b:hashlib.sha256(b).hexdigest()
src=pathlib.Path("../pr1-wt/scripts/frontier_kernel.py").read_text(encoding="utf8")
c=zipfile.ZipFile("nb-1228/z-c22/submission.zip"); y=zipfile.ZipFile("nb-1228/z-youi/submission.zip"); a=zipfile.ZipFile("nb-1228/z-atakan/submission.zip")
C22={2,3,4,6,8,12}
chem={f"dfthcsos/angle_k_{k}.kmb":sha((c if k in C22 else y).read(f"dfthcsos/angle_k_{k}.kmb")) for k in range(15)}
chem["dfthcsos/submission.npz"]=sha(y.read("dfthcsos/submission.npz"))
inv={"invsqrt.kmb":sha(a.read("invsqrt.kmb"))}
for name,task,want,ks in (("qcc-c012-chemistry-mix-3193","chemistry",chem,["borrun/c22-33-9915-how-eight-rows-saved-a-toffoli-gate","youichwada/vqcc-33-98608-v33-dual-3-group-dfthc"]),("qcc-c012-invsqrt-530d96b0","invsqrt",inv,["atakanaldemir/qcc-one-square-two-xor-networks"])):
    cand=dict(task=task,members=want,sha256=list(want.values())[-1])
    s=re.sub(r'CANDIDATE = json\.loads\(.*?\)\n|CANDIDATE = .*\n',lambda m:"CANDIDATE = json.loads('"+json.dumps(cand)+"')\n",src,count=1)
    s=s.replace('source = locate(task, CANDIDATE["sha256"], CANDIDATE["output_path"])','source = pick(CANDIDATE["members"])')
    s=s.replace('def summary(text):','''def pick(want):
    """Copy each wanted member into WORK from whichever attached submission.zip holds that exact file."""
    left, where = dict(want), {}
    for path in sorted(glob.glob("/kaggle/input/**/submission.zip", recursive=True)):
        with zipfile.ZipFile(path) as z:
            for n in [n for n in left if n in z.namelist()]:
                b = z.read(n)
                if hashlib.sha256(b).hexdigest() == left[n]:
                    (WORK / n).write_bytes(b); where[n] = path; del left[n]
    if left:
        raise SystemExit(f"not found: {left}")
    return where


def summary(text):''',1)
    assert "pick(CANDIDATE" in s and "def pick" in s and name[4:8] ; d=pathlib.Path("stage-"+name); d.mkdir(exist_ok=True)
    (d/"frontier_kernel.py").write_text(s,encoding="utf8"); compile(s,"k","exec")
    (d/"kernel-metadata.json").write_text(json.dumps(dict(id="accelra/"+name,title=name.replace("-"," "),code_file="frontier_kernel.py",language="python",kernel_type="script",is_private=True,enable_gpu=False,enable_tpu=False,enable_internet=False,dataset_sources=[],competition_sources=["google-verifiable-quantum-circuit-compilation"],kernel_sources=ks,model_sources=[]),indent=1))
    print(name,len(want))
