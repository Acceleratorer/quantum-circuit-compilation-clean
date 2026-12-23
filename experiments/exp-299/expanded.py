"""Expanded fixed-control XOR dictionary for the Chemistry window synthesizer."""
from pathlib import Path
import hashlib
import itertools
import random
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'exp-298'))
from window import solve,project,CONST
from run import main as run_windows


def dictionary(affine,controls,pool,wires,full,limit,metadata):
    # Include representable XORs even when either original signal is not
    # individually in the fixed end-state span. Normalize complements.
    original=list(dict.fromkeys(controls))
    available=[];seen=set()
    def add(value,output):
        residual,coefficient=project(affine,value)
        if residual:return
        if coefficient&CONST:value^=full;coefficient^=CONST
        if value and value not in seen:
            output.append((value,coefficient));seen.add(value)
    for value in original:add(value,available)
    base_count=len(available)
    extra=[]
    for a,b in itertools.combinations(original,2):add(a^b,extra)
    for q in pool:add(wires[q],extra)
    random.Random(299).shuffle(extra)
    result=(available+extra)[:limit]
    metadata.update(unique_original_controls=len(original),representable_original_controls=base_count,
                    expanded_available_signals=len(available)+len(extra),selected_signals=len(result),
                    seed=299)
    return result


def search(ops,initial,word_wires,full,Span):
    metadata={}
    def factory(*args):return dictionary(*args,metadata)
    candidate,record=solve(ops,initial,word_wires,full,Span,max_signals=1024,
                           max_pairs=200000,seconds=12.,signal_factory=factory)
    if metadata:record['dictionary']=metadata
    return candidate,record


if __name__=='__main__':
    run_windows('tmp/exp299',search,dict(max_signals=1024,max_pairs=200000,seconds=12,seed=299,
                search_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()))
