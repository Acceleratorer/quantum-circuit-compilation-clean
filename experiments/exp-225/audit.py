"""Instrument Kickmix with read-only copies of active controls and outcomes."""
from affine import load, simulate, km, np, sys, json


def audit(lines):
    probes = []
    measured = {}
    gates = {}
    next_wire = 36
    for i,line in enumerate(lines):
        parts = line.split()
        op = parts[0]
        condition = " if "+parts[-1] if " if " in line else ""
        if op in ("CCX","CCZ","CSWAP"):
            gates[i] = next_wire-36
            probes.append(f"X q{next_wire}"+condition)
            for k,wire in enumerate(parts[1:4]):
                probes.append(f"CX {wire} q{next_wire+1+k}"+condition)
            next_wire += 4
        probes.append(line)
        if op=="HMR":
            measured[i] = next_wire-36
            probes.append(f"X q{next_wire} if {parts[2]}")
            next_wire += 1
    c = km.Circuit("\n".join(probes)+"\n")
    sim = km.Simulator(batch_size=1024,seed=225,counting_operations=True)
    rng = np.random.default_rng(225)
    xs = np.concatenate([rng.integers(4**j,min(4**(j+1),3133453),64) for j in range(11)]
                       +[rng.integers(1,3133453,320)])
    sim.write_across_shots(km.array(list(c.register_data["x"])),((xs>>np.arange(22)[:,None])&1).astype(bool))
    sim.do(c)
    values = []
    for k in range(36,next_wire,128):
        wires = km.array([km.q(j) for j in range(k,min(k+128,next_wire))])
        values.extend(int.from_bytes(np.packbits(row,bitorder="little"),"little")
                      for row in sim.read_across_shots(wires))
    outcomes = {i:values[j] for i,j in measured.items()}
    total = 0
    for idx,op,w,q,full,mask,val in simulate(lines,xs,None,outcomes):
        start = gates[idx]
        assert mask==values[start],idx
        assert [q[j]&mask for j in w]==values[start+1:start+4],idx
        total += mask.bit_count()
    assert sim.operation_statistics().num_toffoli_like==total
    return dict(samples=len(xs),gates=len(gates),measurements=len(outcomes),executions=total)


if __name__=="__main__":
    print(json.dumps(audit(load(sys.argv[1]))))
