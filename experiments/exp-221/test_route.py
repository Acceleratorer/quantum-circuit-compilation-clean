"""Check control projections and the flag model against sampled Kickmix states."""
import io
import json
import sys
import zipfile
import numpy as np
from route import constraints, incoming, km, states
from bounds import cuts


def test(archive):
    for s in incoming():
        tests = constraints(s)
        assert len(tests)==7
        assert set(cuts(s))=={x for x in range(1,1024)
                              if all((x&t).bit_count()%2==0 for t in tests)}
    with zipfile.ZipFile(archive) as z:
        circuit = km.Circuit.from_file(io.BytesIO(z.read("invsqrt.kmb")),format="kmb")
    buf = io.BytesIO()
    circuit.to_file(buf,format="kmx")
    lines = buf.getvalue().decode().splitlines()
    model = states(lines)
    rng = np.random.default_rng(221)
    xs = np.concatenate([rng.integers(4**j,min(4**(j+1),3133453),1024) for j in range(11)])
    xs[::1024] = [4**j for j in range(11)]
    xs[1023::1024] = [min(4**(j+1)-1,3133452) for j in range(11)]
    assert xs.min()==1 and xs.max()==3133452
    reg = km.array(list(circuit.register_data["x"]))
    wires = km.array([km.q(i) for i in range(36)])
    sim = km.Simulator(batch_size=1024,seed=221)
    cuts_to_check = (34839,35327)
    parts = [km.Circuit("\n".join(lines[a:b])+"\n") for a,b in zip((0,34839),cuts_to_check)]
    for j,batch in enumerate(xs.reshape(11,-1)):
        sim.clear_for_shot()
        sim.write_across_shots(reg, ((batch>>np.arange(22)[:,None])&1).astype(bool))
        for cut,part in zip(cuts_to_check,parts):
            sim.do(part)
            actual = sim.read_across_shots(wires)
            expected = np.array([[int((int(x)|1<<22)&mask).bit_count()%2 for x in batch]
                                 for mask in model[j][cut]])
            np.testing.assert_array_equal(actual,expected)
    print(json.dumps(dict(samples=len(xs),encodings=105,cuts=cuts_to_check)))


if __name__=="__main__":
    test(sys.argv[1])
