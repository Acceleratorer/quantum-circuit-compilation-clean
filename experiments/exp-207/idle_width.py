"""Find limits on fixed, reversible packing of idle InvSqrt wires."""

import hashlib
import io
import json
import re
import sys
import zipfile

import kickmix as km
import numpy as np


def load(archive):
    with zipfile.ZipFile(archive) as source:
        data = source.read("invsqrt.kmb")
    digest = hashlib.sha256(data).hexdigest()
    if digest != "6b4fea0dd9f213401097b9ac8caee5293ed24acb5604a502c2dee14a98b92d42":
        raise ValueError("Expected exp-205 InvSqrt")
    circuit = km.Circuit.from_file(io.BytesIO(data), format="kmb")
    buf = io.BytesIO()
    circuit.to_file(buf, format="kmx")
    return circuit, buf.getvalue().decode().splitlines(), digest


def prefix(circuit, lines, cut, xs):
    sim = km.Simulator(batch_size=len(xs), seed=207)
    register = km.array(list(circuit.register_data["x"]))
    sim.write_across_shots(register, ((xs >> np.arange(22)[:, None]) & 1).astype(bool))
    sim.do(km.Circuit("\n".join(lines[:cut]) + "\n"))
    return sim.read_across_shots(km.array([km.q(i) for i in range(36)]))


def occupancy(state, idle):
    if not idle:
        return 1
    powers = np.uint64(1) << np.arange(len(idle), dtype=np.uint64)
    return len(np.unique(powers @ state[sorted(idle)].astype(np.uint64)))


def screen(archive):
    circuit, lines, digest = load(archive)
    witnesses = 64 * 4 ** np.arange(8)
    rng = np.random.default_rng(207)
    xs = np.r_[witnesses, np.arange(1, 4089), rng.integers(1, 3133453, 4096)]
    reports = []
    for cut, stop in [(6550, 9145), (11625, 34703)]:
        state = prefix(circuit, lines, cut, xs)
        final = prefix(circuit, lines, stop, xs)
        idle = set(range(36))
        first_failure = None
        for index in range(cut, stop):
            used = set(map(int, re.findall(r"q(\d+)", lines[index])))
            if not idle.intersection(used):
                continue
            idle -= used
            count = occupancy(state, idle)
            if first_failure is None and count * 2 > 2 ** len(idle):
                first_failure = dict(end_exclusive=index + 1, wires=sorted(idle),
                                     observed=count, capacity=2 ** (len(idle) - 1))
        assert idle == {28, 32, 33}
        assert np.array_equal(state[sorted(idle)], final[sorted(idle)])
        codes = np.array([1, 2, 4]) @ state[sorted(idle), :8]
        assert sorted(codes) == list(range(8))
        for snapshot in (state, final):
            assert occupancy(snapshot[:, :8], set(range(36)) - idle) == 1
        reports.append(dict(start=cut, stop=stop, codes=codes.tolist(),
                            first_observed_overflow=first_failure))
    return dict(sha256=digest, samples=len(xs), witnesses=witnesses.tolist(), spans=reports)


if __name__ == "__main__":
    print(json.dumps(screen(sys.argv[1]), indent=2))
