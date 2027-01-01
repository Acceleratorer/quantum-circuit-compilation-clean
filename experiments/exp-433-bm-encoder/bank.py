"""Place Exp-433 into a full 70-word bank and check the untouched suffix."""
import json
import re
import numpy as np

from encoder import OUT, audit, km, p


def relocate(match):
    i = int(match[1])
    if i >= 90:
        raise ValueError(i)
    return f"q{i if i < 48 else i + 792 if i < 78 else i - 30}"


def main():
    source = json.loads((OUT / "feedback.json").read_text())
    rows = p.prepare_corpus()["prefixes"]
    rng = np.random.default_rng(43370)
    words = rng.integers(0, 4096, (len(rows), 70), dtype=np.uint16)
    words[:, :4] = rows
    bits = ((words[:, :, None] >> np.arange(12)) & 1).reshape(len(rows), 840).T
    raw = np.vstack([bits, np.zeros((30, len(rows)))]).astype(bool)
    expected = raw.copy()
    for i, row in enumerate(rows):
        state = p.exp407.bm.bm_prefix_states(row, p.FIELD)[-1].key()
        coeff, aux = p.exp407.state_register(state)
        d = int(words[i, 4])
        for c, value in zip(state[0], reversed(row)):
            d ^= p.FIELD.mul(c, value)
        expected[:60, i] = ((np.array([*coeff, d])[:, None] >> np.arange(12)) & 1).ravel()
        expected[840:, i] = aux
    result = {}
    for name, src, dst in (("encoder", raw, expected), ("decoder", expected, raw)):
        path = OUT / ("feedback_" + name + ".kmb")
        if audit.sha256(path) != source[name]["sha256"]:
            raise ValueError(name)
        original = km.Circuit.from_file(path, format="kmb")
        c = km.Circuit(re.sub(r"\bq(\d+)\b", relocate, str(original)))
        output = OUT / ("bank_" + name + ".kmb")
        c.to_file(output, format="kmb")
        c = km.Circuit.from_file(output, format="kmb")
        assert c.num_qubits == 870 and c.num_bits == 0
        s = km.Simulator(batch_size=len(rows), seed=43370, debug_print=False, counting_operations=True)
        s.use_same_registers_as(c)
        wires = km.array([km.q(i) for i in range(870)])
        s.write_across_shots(wires, src)
        s.do(c)
        actual = np.asarray(s.read_across_shots(wires))
        if not np.array_equal(actual, dst) or np.any(s.read_phase_flipped_across_shots()):
            raise ValueError(name)
        result[name] = dict(sha256=audit.sha256(output), qubits=c.num_qubits, rows=len(rows),
                            mean_toffolis=s.operation_statistics().num_toffoli_like / len(rows),
                            suffix_words=65, value_errors=0, phase_errors=0)
    print(result)
    (OUT / "bank.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    main()
