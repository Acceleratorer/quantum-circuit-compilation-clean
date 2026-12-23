---
id: exp-f228
title: Change the basis of products sharing a control
task: dfthcsos
status: verified_local
date: 2026-12-23
---

Loader 4 now uses 224 CCX instead of 225. The other 17 archive members match [exp-f227](../exp-f227/README.md). The official chemistry verifier passed 78016 shots at 405 qubits and cost 253143869.14926216. Reaction depth fell from 1558 to 1556. The local portfolio projection rose from 33.47531476 to 33.47698785. No submission.

## Method

For products sharing control y, replace each selected nonpivot product xy with (x XOR pivot)y. Toggle the pivot coefficient in downstream forms by the parity of those nonpivot coefficients. The transformation preserves every output. Pick the parity most often absent on both operands so the first encoded batch can skip the pivot. Borrow address wires during encoding, then restore them before cleanup.

Mask 13 selects columns 0, 2 and 3. Loader 4 emits groups of 3, 39, 44 and 37 products with 19 transitions including restoration. All 15 loaders passed the symbolic arbitrary-word and measurement phase checks and the alternate probes. [Tests](../../tests/test_exp228.py) cover all 31 nonempty masks, 64 input assignments and 32 output forms.

A separate experiment in independent.py scheduled the three low monomials of loaders 1, 5, 7 and 11 independently. It tied 3459 CCX per pass and was excluded. Its scratch outputs go under out/independent.

## Reproduce

Restore exp-f227 inputs including its generated loaders. Use project Python from the repository root with assertions enabled. The Kaliden inverse receipt is upstream and M15 reuses the exp-f182 receipt. See [exp-f226](../exp-f226/README.md) for sources and the public loader XOR discrepancy.

```powershell
python -B experiments/exp-f228/build.py
python -B data/verifiers/dfthcsos/verify.py experiments/exp-f228/out/dfthcsos > experiments/exp-f228/verifier.log
python -B experiments/exp-f228/assemble.py
python -B src/tools/portfolio_receipt.py experiments/exp-f228/receipt.json
```
