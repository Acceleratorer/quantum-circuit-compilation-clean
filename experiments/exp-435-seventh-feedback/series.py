"""Check a classical feedback recurrence and price its direct expansion."""
import json
import random
from seventh import OUT, p


def screen(row):
    mul = p.FIELD.mul
    states = p.exp407.bm.bm_prefix_states(row, p.FIELD)
    prediction = [0] * len(row)
    count = 0
    for i, symbol in enumerate(row):
        old = states[i].key()[0]
        new = states[i+1].key()[0]
        d = symbol ^ prediction[i]
        ref = symbol
        for x, y in zip(old, reversed(row[:i])):
            ref ^= mul(x, y)
        if d != ref:
            raise ValueError((i, d, ref))
        # Coefficients of d_i / (C_i * C_{i+1}) up to the last input.
        correction = [d] + [0] * (len(row)-i-1)
        for coeff in (old, new):
            for j in range(1, len(correction)):
                for k, x in enumerate(coeff[:j], 1):
                    y = correction[j-k]
                    if x and y:
                        count += 1
                        correction[j] ^= mul(x, y)
        for j, y in enumerate(correction):
            prediction[i+j] ^= y
    return count


def main():
    rng = random.Random(43570)
    groups = {
        "uniform": [[rng.randrange(4096) for _ in range(70)] for _ in range(8)],
        "delayed": [[0]*n + [rng.randrange(4096) for _ in range(70-n)]
                    for n in (1, 2, 4, 10, 35, 69, 70)],
    }
    # Distinct nonzero field points and nonzero amplitudes give a
    # power-sum family with recurrence order at most the point count.
    samples = []
    for weight in (1, 4, 16, 30, 34, 35):
        loc = rng.sample(range(1, 4096), weight)
        amps = [rng.randrange(1, 4096) for _ in loc]
        row = []
        for _ in range(70):
            y = 0
            for i, x in enumerate(loc):
                y ^= amps[i]
                amps[i] = p.FIELD.mul(amps[i], x)
            row.append(y)
        samples.append(row)
    groups["power_sum"] = samples
    results = {key: [screen(row) for row in rows] for key, rows in groups.items()}
    cost = len(p.ar.tensor(12))
    prefix = json.loads((OUT / "state7.json").read_text())["forward"]["static"]
    gate = 216804
    report = dict(seed=43570, words=70, sequences=sum(map(len, groups.values())),
                  discrepancy_mismatches=0, direct_nonzero_products=results,
                  assumed_toffolis_per_product=cost, dense_example=results["power_sum"][-1]*cost,
                  assumed_total_budget=gate, prefix_roundtrip=2*prefix,
                  remaining_per_step_per_direction=(gate-2*prefix)/126)
    print(report)
    (OUT / "series.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    main()
