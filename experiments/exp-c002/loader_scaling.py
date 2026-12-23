"""exp-c002: loader CCX per pass against table rows, for unstructured 7-bit words.

Kaggle CPU script. Compiles all 15 J = 5 slots with the Apache-2.0 ThemBones
compiler vendored in the public BLTC kit and replays each circuit exactly.
The retained table is the control (exp-234 recorded 3,612 at lb = 4).
"""
import glob, json, multiprocessing as mp, os, sys, time
from pathlib import Path
import numpy as np

ROWS = (517, 643, 832, 1021, 1219)      # N + R*B for RB = 441, 567, 756, 945, 1143


def find(pattern):
    hits = sorted(glob.glob(f"/kaggle/input/**/{pattern}", recursive=True))
    if not hits:
        raise SystemExit(f"missing input {pattern}")
    return hits[0]


sys.path[:0] = [str(Path(find("kickmix/kickmix.so")).parent), str(Path(find("bltc/builders.py")).parent)]


def table(name):
    if name == "retained":
        return np.load(find("submission.npz"))["angle_words"].astype(np.int64)
    return np.random.default_rng(1002).integers(0, 128, (int(name), 75))


def job(args):
    name, k, lb = args
    import builders, replay
    words, t = table(name), time.time()
    dom = replay.Domain(nv=len(words), J=5, brot=7)
    rec = dict(table=name, slot=k, low_bits=lb)
    try:
        st = builders.thembones_module(7).compile_circuit((words, k, lb, 0, 1, True))
        ok, why = replay.check_ops(replay._ops_from_text(st["kmx"]), replay.table_batches(words, dom), k, dom)
        rec.update(toffoli=int(st["toffoli"]), replay=bool(ok), why=str(why)[:120])
    except Exception as exc:
        rec["error"] = f"{type(exc).__name__}: {str(exc)[:160]}"
    rec["seconds"] = round(time.time() - t, 1)
    return rec


if __name__ == "__main__":
    names = ["retained"] + [str(r) for r in ROWS]
    jobs = [(m, k, lb) for m in names for lb in (3, 4, 5) for k in range(15)]
    out = []
    with mp.Pool(os.cpu_count()) as pool:
        for rec in pool.imap_unordered(job, jobs):
            out.append(rec)
            Path("/kaggle/working/loader_scaling_raw.json").write_text(json.dumps(out))
    table_rows = []
    for m in names:
        for lb in (3, 4, 5):
            rs = [r for r in out if r["table"] == m and r["low_bits"] == lb]
            good = [r for r in rs if r.get("replay")]
            table_rows.append(dict(table=m, low_bits=lb, slots_ok=len(good),
                                   ccx_per_pass=sum(r["toffoli"] for r in good) if len(good) == 15 else None,
                                   errors=sorted({r.get("error", r.get("why", "")) for r in rs if not r.get("replay")})[:3]))
            print(table_rows[-1], flush=True)
    Path("/kaggle/working/loader_scaling.json").write_text(json.dumps(table_rows, indent=1))
