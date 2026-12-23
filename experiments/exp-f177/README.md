---
id: exp-f177
title: Guard five V6 carry rotations on their compute predicates
task: invsqrt
status: done
result: Same mean T and cost after 524288 shots per variant.
date: 2026-12-22
---

## Hypothesis

Each of five conditional T gates on q34 follows a reset and writes guarded by a single classical bit. If the write is skipped the rotation acts on zero. Skipping it explicitly should reduce mean T count.

## Prediction

At Q36 and unchanged mean Toffolis, predict 1.0 to 1.5 fewer T gates per shot, saving 9 to 13.5 cost units and gaining roughly 0.002 GM. Reject on any phase, register or workspace failure or no expected savings.

## Method

Validate the reset and conditional writes, wrap each rotation with PUSH_CONDITION and POP_CONDITION, and keep all original HMR and phase corrections. Compare to V6 on a matched seed of 175 for 8192 inputs at 64 shots each, then run the default verifier if improved.

## Results

Both [baseline](baseline.json) and [guarded](guarded.json) passed 524,288 shots. The score was identical at 59855.47395561456, including 4.491495132446289 T gates per shot. The rewrite added ten instructions. The prediction failed.

## Explanation

In [Atakan Aldemir V6](https://www.kaggle.com/code/atakanaldemir/qcc-one-borrowed-qubit-17-adders), b1408 starts at zero and has no writer. Each of b1409, b1451, b1493, b1535 and b1567 is initialized to one and inverted only if b1408 is set. The proposed guards are therefore constant true. Future predicate screens should propagate classical constants first.

## Reproduction

Run the commands from the repository root after [restoring V6](../../module/public-portfolio.md).

```powershell
$py = ".venv/Scripts/python.exe"
$verify = "data/verifiers/invsqrt/verify_submission_invsqrt.py"
& $py -I experiments/exp-f177/build.py
& $py -I $verify tmp/v6.kmb --max-x 8192 --seed 175
& $py -I $verify experiments/exp-f177/out/invsqrt.kmb --max-x 8192 --seed 175
```

## Status

2026-12-22 closed. No full run warranted. Keep V6.
