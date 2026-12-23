"""Chemistry staging feasibility before implementing a new emitter."""
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

SOURCE='06e259ba9cfda30b26905149977e8ab8e0bf294247a00de488081d7c73e69e30'


def main():
    root=Path('tmp/exp312');root.mkdir(exist_ok=False)
    source=Path('tmp/exp258/inputs/submission.npz')
    assert hashlib.sha256(source.read_bytes()).hexdigest()==SOURCE
    with np.load(source,allow_pickle=False) as z:words=z['angle_words']
    sys.path.insert(0,'tmp/exp210_kit/python/bltc')
    import builders
    core=builders.thembones_module(7);original_cap=core.QUBIT_CAP
    assert original_cap==128
    report=dict(source_npz_sha256=SOURCE,compiler_sha256=builders.TB_SHA256,status='running',slots=[],
                scope='Benign Chemistry only. Raising the cap inside this isolated analysis process produces resource proxies, not an accepted circuit. The unchanged canonical-control template is the capacity model.')
    for slot,parent in [(0,244),(7,239),(14,199)]:
        try:core.analyze(words,slot,3)
        except ValueError as exc:stock=str(exc)
        else:raise AssertionError('Expected stock low3 cache-cap rejection changed')
        core.QUBIT_CAP=256
        try:
            an=core.analyze(words,slot,3)
            prods,log=core.decompose(an,0,1,'auto')
        finally:core.QUBIT_CAP=original_cap
        # The original product template materializes both high affine forms
        # from individually cached canonical monomials around one CCX.
        available=original_cap-an.n_sel-5*7+an.n_clean-len(an.comp)
        needs=[]
        for i,(_,b1,_,b2,_,phase) in enumerate(prods):
            monomials=[j+1 for j in core.bits(b1|b2) if (j+1)&j]
            needs.append(dict(product=i,phase=phase,canonical_high_monomials=len(monomials)))
        total=an.infra+len(prods)
        row=dict(slot=slot,parent_toffoli=parent,stock_low3_rejection=stock,
                 high_monomials=len(an.hi_list),computed_low_monomials=len(an.comp),
                 all_low_cached_high_slots=available,unbounded_infrastructure=an.infra,
                 unbounded_product_count=len(prods),unbounded_toffoli_proxy=total,
                 no_extra_toffoli_headroom=parent-total,
                 max_high_support_per_product=max(r['canonical_high_monomials'] for r in needs),
                 products_exceeding_available_high_slots=sum(r['canonical_high_monomials']>available for r in needs),
                 product_high_support=needs,compiler_log=log)
        report['slots'].append(row)
        (root/'preflight.json').write_text(json.dumps(report,indent=2)+'\n')
        print(json.dumps({k:v for k,v in row.items() if k not in ('product_high_support','compiler_log')}),flush=True)
    report['status']='complete';(root/'preflight.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':main()
