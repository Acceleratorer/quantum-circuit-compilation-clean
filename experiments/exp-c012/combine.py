"""Bundle = base bundle with every member of the given kernels' candidate.zip; DQI from a given zip.
usage: combine.py DQI_ZIP OUT_ZIP KERNEL_OUT...   (each KERNEL_OUT must be an all-PASS verify.json)"""
import hashlib, json, sys, zipfile

dqi, out, *kernels = sys.argv[1:]
sha = lambda b: hashlib.sha256(b).hexdigest()
base = zipfile.ZipFile("base/submission.zip")
data = {n: base.read(n) for n in base.namelist()}
data["dqi.kmb"] = zipfile.ZipFile(dqi).read("dqi.kmb")
for d in kernels:
    v = json.load(open(d + "/verify.json"))
    assert v["results"] and all(r["status"] == "PASS" and r["exit_code"] == 0 for r in v["results"].values()), d
    z = zipfile.ZipFile(d + "/candidate.zip")
    new = {n: z.read(n) for n in z.namelist()}
    assert {n: sha(b) for n, b in new.items()} == v["files"] and set(new) <= set(data), d
    data.update(new)
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for n, b in data.items():
        z.writestr(n, b)
with zipfile.ZipFile(out) as z:
    got = {n: sha(z.read(n)) for n in z.namelist()}
assert got == {n: sha(b) for n, b in data.items()} and len(got) == 18
digest = sha(open(out, "rb").read())
json.dump(dict(zip_sha256=digest, members=got), open(out + ".json", "w"), indent=1)
print(out, digest[:8], {n: h[:8] for n, h in got.items() if "angle" not in n})
