"""Bundle = base bundle with invsqrt.kmb and dfthcsos/* taken from a verified public zip; DQI from a given zip.
usage: combine.py SOURCE_ZIP DQI_ZIP OUT_ZIP  (members checked against the verify.json files of the kernels)"""
import hashlib, json, sys, zipfile
src, dqi, out = sys.argv[1:4]
sha = lambda b: hashlib.sha256(b).hexdigest()
want = {}
for d in ("out-invsqrt-6e0676676da0", "out-chemistry-1226e"):
    v = json.load(open(d + "/verify.json"))
    assert all(r["status"] == "PASS" and r["exit_code"] == 0 for r in v["results"].values()), d
    want.update(v["files"])
base = zipfile.ZipFile("base/submission.zip"); s = zipfile.ZipFile(src); q = zipfile.ZipFile(dqi)
names = base.namelist()
data = {n: (q.read(n) if n == "dqi.kmb" else s.read(n) if n in want else base.read(n)) for n in names}
for n, h in want.items():
    assert sha(data[n]) == h, n
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for n in names: z.writestr(n, data[n])
got = {n: sha(zipfile.ZipFile(out).read(n)) for n in names}
assert got == {n: sha(b) for n, b in data.items()} and len(got) == 18
json.dump(dict(zip_sha256=sha(open(out, "rb").read()), members=got), open(out + ".json", "w"), indent=1)
print(out, sha(open(out, "rb").read())[:8], {n: h[:8] for n, h in got.items() if n in ("dqi.kmb", "invsqrt.kmb", "dfthcsos/submission.npz")})
