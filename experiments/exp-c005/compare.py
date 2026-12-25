"""Compare DQI decoders from their verifier runs (runs.json) and score final-pick pairs.

Board score of a bundle with our invsqrt and chemistry: GM = 33.94667 * (c0 / c) ** (1/3), where c0 is the
f49a1192 default-salt cost behind the 33.94667 board score. A private draw is modelled as one more 102,400-shot
run, drawn from the decoder's own runs; a pair scores the better of its two draws. An equivalent copy
(`same_as`) runs the same logic with its own draws, so its runs pool with the original's.

    python experiments/exp-c005/compare.py
"""
import json
import math
from itertools import product
from pathlib import Path

data = json.loads((Path(__file__).parent / "runs.json").read_text(encoding="utf-8"))
GM0, C0 = data["ours"]["team_best"], data["ours"]["dqi_f49a1192_default"]
gm = lambda cost: GM0 * (C0 / cost) ** (1 / 3)
dec = data["decoders"]
runs = {k: d["runs"] for k, d in dec.items()}
pooled = {k: rs + [r for c in dec if dec[c].get("same_as") == k for r in runs[c]]
          for k, rs in runs.items() if "same_as" not in dec[k]}


def row(name, rs):
    n, cost = len(rs), [r[1] for r in rs]
    fails, clean = sum(r[2] for r in rs), [r[1] for r in rs if r[2] == 0]
    mean = sum(cost) / n
    sem = (sum((c - mean) ** 2 for c in cost) / (n - 1) / n) ** 0.5
    cm = sum(clean) / len(clean)
    print(f"| {name} | {n} | {fails} | {fails / n:.2f} | {len(clean)} | {mean:.5e} | {sem:.1e} | {cm:.5e} "
          f"| {sum(r[3] for r in rs) / n:,.0f} | {gm(cm):.5f} | {gm(mean):.5f} |")


print("| Decoder | Runs | Failed shots | Per run | Clean runs | Mean cost | SEM | Clean cost | Mean T | GM clean | GM mean |")
print("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
for k, rs in runs.items():
    row(f"`{k}`" + (f" (copy of `{dec[k]['same_as']}`)" if "same_as" in dec[k] else ""), rs)
for k, rs in pooled.items():
    if len(rs) > len(runs[k]):
        row(f"`{k}` with its copy", rs)

# Exact conditional test: given all failed shots, does a2171054 hold fewer than its share of runs?
A, others = pooled["a2171054"], pooled["f49a1192"] + pooled["e00da566"]
na, fa, no, fo = len(A), sum(r[2] for r in A), len(others), sum(r[2] for r in others)
p, tot = na / (na + no), fa + fo
lower = sum(math.comb(tot, i) * p ** i * (1 - p) ** (tot - i) for i in range(fa + 1))
print(f"\na2171054 {fa}/{na} runs against the other two pooled {fo}/{no}: rate ratio {(fa / na) / (fo / no):.2f}, "
      f"one-sided p = {lower:.3f} (binomial, {tot} failed shots, share {p:.3f})")
lam = (fa + fo) / (na + no)
print(f"At one shared Poisson rate ({lam:.2f} failed shots per run), any pair of independent draws has "
      f"P(at least one clean draw) = {1 - (1 - math.exp(-lam)) ** 2:.2f}.")

print("\n| Pair | P(at least one clean draw) | Expected best GM |")
print("|---|---:|---:|")
for a, b in (("a2171054", "e00da566"), ("a2171054", "f49a1192"), ("a2171054", "a2171054")):
    pairs = list(product(pooled[a], pooled[b]))
    clean = sum(x[2] == 0 or y[2] == 0 for x, y in pairs) / len(pairs)
    best = sum(max(gm(x[1]), gm(y[1])) for x, y in pairs) / len(pairs)
    name = f"`{a}` + its equivalent copy" if a == b else f"`{a}` + `{b}`"
    print(f"| {name} | {clean:.2f} | {best:.5f} |")
