"""Resynthesize phase-free Chemistry windows using fixed end-state controls."""
import itertools
import time

CONST=1<<128


def project(span,value):
    """Canonical linear quotient: clear every pivot, including below free bits.

    The upstream membership reducer stops at the first free leading bit;
    its partial remainder must not be used as a linear quotient map.
    """
    coefficient=0
    for pivot in sorted(span.piv,reverse=True):
        if value>>pivot&1:
            row,tag=span.piv[pivot];value^=row;coefficient^=tag
    return value,coefficient


def apply(wires,op,full):
    name,args,condition=op
    assert condition is None
    if name=='X':wires[args[0]]^=full
    elif name=='CX':wires[args[1]]^=wires[args[0]]
    elif name=='CCX':wires[args[2]]^=wires[args[0]]&wires[args[1]]
    else:raise AssertionError('Phase/measurement operations cannot enter a synthesis window')


def segments(ops):
    start=0
    for i,(name,args,condition) in enumerate(ops):
        if condition is not None or name not in ('X','CX','CCX'):
            if start<i:yield start,i
            start=i+1
    if start<len(ops):yield start,len(ops)


def indices(mask):
    while mask:
        bit=mask&-mask;yield bit.bit_length()-1;mask^=bit


def product_ops(first,second,targets):
    """Compute two independent affine pool forms in place, inject, then undo."""
    physical=(1<<128)-1
    a,b=first&physical,second&physical
    assert a and b and a!=b and targets
    q1=(a&-a).bit_length()-1
    prep=[('CX',[q,q1],None) for q in indices(a^(1<<q1))]
    if first&CONST:prep.append(('X',[q1],None))
    # Rewrite the second form after the first basis-row replacement.
    if b>>q1&1:
        b^=a^(1<<q1)
        second^=first&CONST
    choices=b&~(1<<q1);assert choices
    q2=(choices&-choices).bit_length()-1
    prep += [('CX',[q,q2],None) for q in indices(b^(1<<q2))]
    if second&CONST:prep.append(('X',[q2],None))
    pivot,*tail=targets
    assert pivot not in set(indices(a|b)) and all(q not in set(indices(a|b)) for q in tail)
    fan=[('CX',[pivot,q],None) for q in tail]
    return prep+fan+[('CCX',[q1,q2,pivot],None)]+list(reversed(fan))+list(reversed(prep))


def solve(ops,initial,word_wires,full,Span,max_signals=192,max_pairs=20000,seconds=12.,signal_factory=None):
    original=initial.copy();stripped=initial.copy();kept=[];controls=[];removed=0
    for op in ops:
        name,args,condition=op
        assert condition is None and name in ('X','CX','CCX')
        if name=='CCX' and args[2] in word_wires:
            controls.extend([original[args[0]],original[args[1]]]);removed+=1
        else:
            kept.append(op);apply(stripped,op,full)
        apply(original,op,full)
    report=dict(removed_word_ccx=removed,accepted=False)
    if not removed:return None,dict(report,reason='no_word_ccx')
    difference=[a^b for a,b in zip(original,stripped)]
    if any(value for q,value in enumerate(difference) if q not in word_wires):
        return None,dict(report,reason='removal_changes_nonword_end_state')
    targets=[q for q,value in enumerate(difference) if value]
    pool=[q for q,value in enumerate(difference) if not value]
    affine=Span();affine.add(full,CONST)
    for q in pool:affine.add(stripped[q],1<<q)
    target_span=Span()
    for q in targets:target_span.add(project(affine,difference[q])[0])
    rank=len(target_span)
    report.update(target_feature_rank=rank,affine_control_rank=len(affine),mutable_targets=len(targets))
    if rank>=removed:
        return None,dict(report,reason='fixed_pool_feature_rank_has_no_gate_budget')
    signals=[];seen=set()
    def add_signal(value):
        residual,coefficient=project(affine,value)
        if residual:return
        if coefficient&CONST:value^=full;coefficient^=CONST
        if value and value not in seen and len(signals)<max_signals:
            signals.append((value,coefficient));seen.add(value)
    for value in controls:add_signal(value)
    original_signals=[v for v,_ in signals]
    for q in pool:add_signal(stripped[q])
    for a,b in itertools.combinations(original_signals,2):
        add_signal(a^b)
        if len(signals)>=max_signals:break
    if signal_factory is not None:
        signals=signal_factory(affine,controls,pool,stripped,full,max_signals)
        assert len(signals)<=max_signals and len({v for v,c in signals})==len(signals)
        for value,coefficient in signals:
            assert value and not coefficient&~((1<<129)-1)
            reconstructed=full if coefficient&CONST else 0
            for q in indices(coefficient&((1<<128)-1)):
                assert q in pool
                reconstructed^=stripped[q]
            assert reconstructed==value
    selected=[];features=Span();tested=0;started=time.perf_counter();reason='signal_pairs_exhausted'
    if rank:
        for (a,ca),(b,cb) in itertools.combinations(signals,2):
            if tested>=max_pairs or time.perf_counter()-started>=seconds:
                reason='pair_or_time_budget';break
            tested+=1;product=a&b;residual=project(affine,product)[0]
            if residual and not target_span.reduce(residual)[0] and features.add(residual):
                selected.append((product,ca,cb))
                if len(features)==rank:reason='target_minimal_product_basis_found';break
    report.update(signals=len(signals),pairs_tested=tested,product_feature_rank=len(features),
                  search_seconds=time.perf_counter()-started)
    if len(features)<rank:return None,dict(report,reason=reason)
    complete=affine.copy()
    for j,(product,_,_) in enumerate(selected):complete.add(product,1<<(129+j))
    expressions={}
    for q in targets:
        residual,coefficient=complete.reduce(difference[q]);assert not residual
        expressions[q]=coefficient
    replacement=[]
    for j,(_,first,second) in enumerate(selected):
        fanout=[q for q in targets if expressions[q]>>(129+j)&1]
        assert fanout
        replacement+=product_ops(first,second,fanout)
    for q,coefficient in expressions.items():
        if coefficient&CONST:replacement.append(('X',[q],None))
        for source in indices(coefficient&((1<<128)-1)):
            assert source in pool and source!=q
            replacement.append(('CX',[source,q],None))
    checked=stripped.copy()
    for op in replacement:apply(checked,op,full)
    assert checked==original, 'Full two-pass window end state must match exactly'
    assert len(selected)<removed
    return kept+replacement,dict(report,accepted=True,reason='exact_window_replacement',
                                 inserted_ccx=len(selected),saved_ccx=removed-len(selected),
                                 exact_end_state=True)
