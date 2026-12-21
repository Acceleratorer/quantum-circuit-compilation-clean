"""Code-preserving Chemistry dictionary pruning with numerical span-error screens."""
import hashlib
import io
import json
from pathlib import Path
import sys
import zipfile

import numpy as np
from scipy.linalg import solve_triangular


def deletion_gains(y,z):
    y2=(y*y).sum(axis=0);z2=(z*z).sum(axis=0);yz=(y*z).sum(axis=0)
    return 2*z2/y2-(yz/y2)**2


def remove_direction(y,z,index):
    scale=float(np.linalg.norm(y[:,index]));v=y[:,index]/scale;av=z[:,index]/scale
    alpha=v@y;beta=v@z;s=float(v@av)
    updated_z=z-np.outer(av,alpha)-np.outer(v,beta-s*alpha)
    updated_y=y-np.outer(v,alpha)
    keep=np.arange(y.shape[1])!=index
    return updated_y[:,keep],updated_z[:,keep]


def select(r,a,outside,pools,desired,progress=False):
    n=r.shape[0]
    y=solve_triangular(r.T,np.eye(n),lower=True)
    z=a@y
    ids=np.arange(n);active_pools=np.asarray(pools).copy()
    counts=np.bincount(pools,minlength=len(desired))
    desired=np.minimum(desired,counts)
    error2=float(outside);steps=[]
    while np.any(counts>desired):
        gains=deletion_gains(y,z)
        allowed=counts[active_pools]>desired[active_pools]
        index=int(np.argmin(np.where(allowed,gains,np.inf)))
        gain=float(gains[index]);assert np.isfinite(gain) and gain>=-1e-10
        removed=int(ids[index]);error2+=max(0.,gain)
        counts[active_pools[index]]-=1
        y,z=remove_direction(y,z,index)
        ids=np.delete(ids,index);active_pools=np.delete(active_pools,index)
        steps.append(dict(removed=removed,predicted_floor=float(np.sqrt(error2))))
        if progress and len(steps)%50==0:
            print(json.dumps(dict(removed_count=len(steps),predicted_floor=float(np.sqrt(error2)))),flush=True)
    basis=np.linalg.qr(r[:,ids],mode='reduced')[0]
    reduced=basis.T@a@basis
    direct=float(np.sqrt(outside+np.linalg.norm(a-basis@reduced@basis.T)**2))
    assert abs(direct-np.sqrt(error2))<1e-6,('projection update disagreement',direct,np.sqrt(error2))
    return ids,dict(removed_count=len(steps),predicted_floor=float(np.sqrt(error2)),
                    independently_projected_floor=direct,steps=steps)


def mapping_for(selected,bases,weights):
    selected=set(map(int,selected));mapping=np.empty((9,bases),dtype=int)
    for group in range(9):
        for residue in range(16):
            positions=[j for j in range(bases) if (76+group*bases+j)%16==residue]
            available=[127*group+j for j in range(127) if 127*group+j in selected and (76+127*group+j)%16==residue]
            assert available or not positions
            while len(available)<len(positions):
                duplicate=max(available,key=lambda k:float(np.linalg.norm(weights[group,k%127])))
                available.append(duplicate)
            assert len(available)==len(positions)
            mapping[group,positions]=sorted(available)
    assert np.all((76+mapping.ravel())%16==np.arange(76,76+9*bases)%16)
    return mapping


def run(archive,verifier_dir,output):
    root=Path(output);assert not root.exists(),'Use a new output directory'
    root.mkdir(parents=True)
    sys.path.insert(0,verifier_dir)
    import verify
    from scoreinfra.dfthc_math import reconstruct_u_vectors
    with zipfile.ZipFile(archive) as z:raw=z.read('dfthcsos/submission.npz');p=dict(np.load(io.BytesIO(raw)))
    sha=hashlib.sha256(raw).hexdigest()
    assert sha=='06e259ba9cfda30b26905149977e8ab8e0bf294247a00de488081d7c73e69e30'
    inputs=verify.load_inputs(p)
    vec=reconstruct_u_vectors(p['angle_words']/64,p['tree_edges'])[76:]
    i,j=np.tril_indices(76);scale=np.where(i==j,1.,np.sqrt(2.))
    leaves=vec[:,i]*vec[:,j]*scale
    target=inputs.ref['tei'][i[:,None],j[:,None],i,j]*scale[:,None]*scale
    shift=np.outer(inputs.S[i,j]*scale,i==j);target+=(shift+shift.T)/2
    q,r=np.linalg.qr(leaves.T,mode='reduced')
    singular=np.linalg.svd(r,compute_uv=False)
    assert singular[-1]>singular[0]*1e-10,'Source columns need rank-revealing treatment'
    a=q.T@target@q
    outside=float(np.linalg.norm(target-q@a@q.T)**2)
    pools=np.array([g*16+(76+127*g+b)%16 for g in range(9) for b in range(127)])
    report=dict(source_npz_sha256=sha,scope='Numerical unconstrained span floors; not feasible grouped factors or candidate scores',
                source_condition_number=float(singular[0]/singular[-1]),source_span_floor=float(np.sqrt(outside)),
                residue_modulus=16,variants=[],status='running')
    for bases in (126,123,119,111,103,95,63):
        desired=np.zeros(144,dtype=int)
        for g in range(9):
            for b in range(bases):desired[g*16+(76+g*bases+b)%16]+=1
        selected,row=select(r,a,outside,pools,desired,progress=True)
        mapping=mapping_for(selected,bases,p['W'])
        words=np.concatenate([p['angle_words'][:76],p['angle_words'][76:][mapping].reshape(-1,75)])
        np.savez(root/f'b{bases}.npz',mapping=mapping,angle_words=words,selected_unique=selected)
        h=verify.heuristic_costs(76,9,bases,45,7)
        row.update(bases=bases,unique_leaves=len(selected),table_rows=len(words),
                   duplicate_slots=9*bases-len(selected),floor_passes_20mHa=row['independently_projected_floor']<=.02,
                   heuristic_toffoli=h['toffoli'],conditional_total_qubits=h['qubits']+35)
        report['variants'].append(row)
        (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
        print(json.dumps({k:v for k,v in row.items() if k!='steps'}),flush=True)
    report['status']='complete'
    (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':run(*sys.argv[1:])
