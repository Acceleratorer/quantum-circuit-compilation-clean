"""Reproduce two counterexamples to reusing carry wires in exp-208."""

import hashlib
import io
import json
import sys
import zipfile

import kickmix as km
import numpy as np


def inspect(archive):
    with zipfile.ZipFile(archive) as src:
        data = src.read("invsqrt.kmb")
    digest = hashlib.sha256(data).hexdigest()
    if digest != "25090d7b9d851fea509636d12b3aa514a6856923ec01f1d42b2f7fe68f9376d2":
        raise ValueError("Expected exp-208 InvSqrt")
    circuit = km.Circuit.from_file(io.BytesIO(data), format="kmb")
    buf = io.BytesIO()
    circuit.to_file(buf, format="kmx")
    lines = buf.getvalue().decode().splitlines()
    reg = km.array(list(circuit.register_data["x"]))
    wires = km.array([km.q(j) for j in range(36)])
    xs = np.arange(1, 65537)
    report = {}
    for cut in (30629, 35327):
        prefix = km.Circuit("\n".join(lines[:cut]) + "\n")
        sim = km.Simulator(batch_size=1024, seed=209)
        errors = []
        for batch in np.split(xs, 64):
            sim.clear_for_shot()
            sim.write_across_shots(reg, ((batch >> np.arange(22)[:, None]) & 1).astype(bool))
            sim.do(prefix)
            q = sim.read_across_shots(wires).astype(bool)
            if cut == 30629:
                wrong = q[29]
            else:
                wrong = q[31] ^ (q[25] & ~q[10] & ~q[11])
            errors.extend(batch[wrong].tolist())
        report[cut] = dict(count=len(errors), first=errors[:5], last=errors[-1],
                           initial_interval=errors == list(range(1, len(errors) + 1)))
    return dict(sha256=digest, inputs=len(xs), violations=report)


if __name__ == "__main__":
    print(json.dumps(inspect(sys.argv[1]), indent=2))
