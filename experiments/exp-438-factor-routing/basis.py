"""All field factors and a basis of word inputs on both legal branches."""
import numpy as np

from routing import OUT, seventh, state8
from encoder import km, masked_product, routed_scale


def reference(rows):
    field = state8.p.FIELD
    factor, word, grow = np.asarray(rows, dtype=np.uint16).T
    inverse = np.array([field.inv(i) if i else 0 for i in range(4096)], dtype=np.uint16)
    dirty = np.random.default_rng(438).integers(4096, size=len(rows), dtype=np.uint16)
    delta = np.array([field.mul(f, w) if g else 0 for f, w, g in rows], dtype=np.uint16)

    def pack(value, target):
        words = np.stack([value, factor, inverse[factor], np.zeros_like(word), target])
        bits = ((words[:, None, :] >> np.arange(12)[None, :, None]) & 1)
        return np.vstack((bits.reshape(60, -1), grow)).astype(bool)

    return pack(word, dirty), pack(np.where(grow, delta, word), dirty ^ delta), {}


if __name__ == "__main__":
    builder = km.CircuitBuilder()
    wires = builder.alloc_qubits(61)
    w, f, inv, tmp, dst = (wires[i:i+12] for i in range(0, 60, 12))
    grow = wires[60]
    masked_product(builder, f, w, dst, grow, tmp)
    routed_scale(builder, w, f, inv, tmp, grow)
    rows = [(factor, word, g) for g in (0, 1) for factor in range(g, 4096)
            for word in (0, *(1 << j for j in range(12)))]
    seventh.check(builder.finish_circuit(), [("basis", rows)], 61, reference, "basis", out=OUT)
