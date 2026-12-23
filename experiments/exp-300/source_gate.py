"""Inert source inventory for Chemistry generators; never imports downloaded code."""
import ast
from datetime import datetime,timezone
from pathlib import Path
import hashlib
import json


def describe(path):
    raw=path.read_bytes();tree=ast.parse(raw.decode('utf-8-sig'))
    imports=[]
    for node in tree.body:
        if isinstance(node,ast.Import):imports += [x.name for x in node.names]
        elif isinstance(node,ast.ImportFrom):imports.append(node.module)
    return dict(path=str(path),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),
                top_level_imports=imports,parsed_not_executed=True)


def main():
    root=Path('tmp/exp300');assert not root.exists();root.mkdir()
    syed=Path('tmp/public_safe_refresh/syed_chem_generator_20261222/dfthcsos_generator/dfthcsos_generator')
    tb=Path('tmp/public_safe_refresh/thembones_chem_full_20261222')
    comparison=syed/'COMPARISON.md'
    rebuild=syed/'rebuild.py'
    assert '1220,75' in rebuild.read_text() and '4028' in comparison.read_text()
    report=dict(recorded_utc=datetime.now(timezone.utc).isoformat(),
        syed=dict(url='https://www.kaggle.com/datasets/syed3000/vqcc-own-circuit-portfolio',
            files=[describe(rebuild),describe(syed/'compiler/stream_compact.py')],
            comparison_sha256=hashlib.sha256(comparison.read_bytes()).hexdigest(),
            upstream_reported_cost=295006518.9699476,upstream_loader_toffoli_per_pass=4028,
            upstream_rows=1220,upstream_word_bits=8,retained_rows=1219,retained_word_bits=7,
            retained_loader_toffoli_per_pass=3220,
            decision='Not a drop-in generator for retained shape/word width; code not executed'),
        thembones=dict(url='https://www.kaggle.com/datasets/danishlynxthembones/vqcc-thembones-milestone-generators',
            files=[describe(tb/'chem/tools'/name) for name in ('chem_ld2_engine.py','chem_ld2_engx.py','chem_c3_emit5dead.py')],
            license_sha256=hashlib.sha256((tb/'LICENSE').read_bytes()).hexdigest(),
            decision='Richer source than the existing wrapper; imports, helper dependencies, input-plan compatibility and bounded execution remain to be established before use'),
        scope='Selective Chemistry source downloads and inert AST inspection only. No downloaded generator imported/executed, '
              'no output circuit, native verifier run, archive or submission. This does not identify a generator matching the retained staged loader.')
    (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report),flush=True)


if __name__=='__main__':main()
