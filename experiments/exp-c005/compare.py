"""Compare DQI decoders from their verifier runs (runs.json) and score final-pick pairs.

Board score of a bundle with our invsqrt and chemistry: GM = 33.94667 * (c0 / c) ** (1/3), where c0 is the
f49a1192 default-salt cost behind the 33.94667 board score. A private draw is modelled as one more 102,400-shot
run, drawn from the decoder's own runs; a pair scores the better of its two draws.

    python experiments/exp-c005/compare.py
"""
import json
import math
from itertools import product
from pathlib import Path

data = json.loads((Path(__file__).parent / "runs.json").read_text(encoding="utf-8"))
GM0, C0 = data["ours"]["team_best"], data["ours"]["dqi_f49a1192_default"]
gm = lambda cost: GM0 * (C0 / cost) ** (1 / 3)
runs = {k: d["runs"] for k, d in data["decoders"].items()}

print("| Decoder | Runs | Failed shots | Per run | Clean runs | Mean cost | SEM | Clean cost | Mean T | GM clean | GM mean |")
print("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
for k, rs in runs.items():
    n, cost = len(rs), [r[1] for r in rs]
    fails, clean = sum(r[2] for r in rs), [r[1] for r in rs if r[2] == 0]
    mean = sum(cost) / n
    sem = (sum((c - mean) ** 2 for c in cost) / (n - 1) / n) ** 0.5
    cm = sum(clean) / len(clean)
    print(f"| `{k}` | {n} | {fails} | {fails / n:.2f} | {len(clean)} | {mean:.5e} | {sem:.1e} | {cm:.5e} "
          f"| {sum(r[3] for r in rs) / n:,.0f} | {gm(cm):.5f} | {gm(mean):.5f} |")

# Exact conditional test: given all failed shots, does a2171054 hold fewer than its share of runs?
na, fa = len(runs["a2171054"]), sum(r[2] for r in runs["a2171054"])
no, fo = sum(len(runs[k]) for k in ("f49a1192", "e00da566")), sum(r[2] for k in ("f49a1192", "e00da566") for r in runs[k])
p, tot = na / (na + no), fa + fo
lower = sum(math.comb(tot, i) * p ** i * (1 - p) ** (tot - i) for i in range(fa + 1))
print(f"\na2171054 {fa}/{na} runs against the other two pooled {fo}/{no}: rate ratio {(fa / na) / (fo / no):.2f}, "
      f"one-sided p = {lower:.3f} (binomial, {tot} failed shots, share {p:.3f})")

print("\n| Pair | P(at least one clean draw) | Expected best GM |")
print("|---|---:|---:|")
for a, b in (("a2171054", "e00da566"), ("a2171054", "f49a1192"), ("a2171054", "a2171054")):
    pairs = list(product(runs[a], runs[b]))
    clean = sum(x[2] == 0 or y[2] == 0 for x, y in pairs) / len(pairs)
    best = sum(max(gm(x[1]), gm(y[1])) for x, y in pairs) / len(pairs)
    name = f"`{a}` + an equivalent copy of `{a}` with its own draw" if a == b else f"`{a}` + `{b}`"
    print(f"| {name} | {clean:.2f} | {best:.5f} |")
