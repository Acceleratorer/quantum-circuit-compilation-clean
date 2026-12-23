"""Price chemistry shapes at a fixed lambda and compute the loader budget to lead."""
import sys
import json
import math
import io
import zipfile
import numpy as np


def table_rank(archive):
    with zipfile.ZipFile(archive) as z:
        w = np.load(io.BytesIO(z.read('dfthcsos/submission.npz')))['angle_words']
    full,remainder = divmod(len(w),16)
    bits = (w[...,None]>>np.arange(7))&1
    x = bits[:16*full].reshape(full,16,75,7)
    cells = (x^x[:,:1]^x[:1]^x[0,0]).reshape(-1,75,7)
    if remainder>1:
        tail = bits[16*full:]
        extra = tail[1:]^tail[:1]^bits[1:remainder]^bits[:1]
        cells = np.concatenate([cells,extra])
    def rank(a):
        pivots = {}
        for col in a.T:
            v = int.from_bytes(np.packbits(col,bitorder='little'),'little')
            while v and v.bit_length() in pivots:
                v ^= pivots[v.bit_length()]
            if v:
                pivots[v.bit_length()] = v
        return len(pivots)
    slot = []
    for k in range(15):
        delta = cells[:,5*k:5*k+5].copy()
        if k:
            delta ^= cells[:,5*k-5:5*k]
        slot.append(rank(delta.reshape(len(cells),35)))
    joint = rank(cells.reshape(len(cells),525))
    assert sum(slot)>=joint
    return dict(slots=slot,total=sum(slot),joint=joint,partial_bank=True)


def survey(verifier_dir):
    sys.path.insert(0,verifier_dir)
    import verify
    baseline_cost = 244110051.09578738
    baseline_score = 33.64876
    target_score = 36.97325
    lam = 46.86214172781673
    target_cost = baseline_cost*(baseline_score/target_score)**3
    rows = []
    for r in range(4,33):
        for b in (31,47,63,79,95,111,127):
            for c in range(math.ceil(290/r),math.floor(450/r)+1):
                if r*min(b,c)<290:
                    continue
                h = verify.heuristic_costs(76,r,b,c,7)
                # J=5 word registers are persistent. Heuristic scratch
                # is shared with loader scratch, as in resource_costs.
                q = h['qubits']+35
                allowed = math.ceil((target_cost/(lam*q)-h['toffoli'])/2)-1
                current_loader_cost = lam*(h['toffoli']+6440)*q
                rows.append(dict(R=r,B=b,C=c,rows=76+r*b,qubits=q,
                                 heuristic_toffoli=h['toffoli'],max_loader_per_pass=allowed,
                                 cost_at_3220=current_loader_cost,
                                 projected_score=baseline_score*(baseline_cost/current_loader_cost)**(1/3)))
    def choose(r,b,c):
        return next(x for x in rows if (x['R'],x['B'],x['C'])==(r,b,c))
    parent = choose(9,127,45)
    assert parent['qubits']==405 and parent['heuristic_toffoli']==6422
    assert abs(parent['cost_at_3220']/baseline_cost-1)<1e-9
    return dict(lambda_eff=lam,target_cost=target_cost,shapes=len(rows),
                parent=parent,bltc_tile=choose(22,63,19),
                best_at_fixed_loader=sorted(rows,key=lambda x:x['cost_at_3220'])[:12])


if __name__=='__main__':
    result = survey(sys.argv[1])
    if len(sys.argv)>2:
        result['table_rank'] = table_rank(sys.argv[2])
    print(json.dumps(result,indent=2))
