from importlib import import_module
import unittest

import kickmix as km
import numpy as np

paired = import_module('experiments.exp-f195.build')
base = paired.base


class StrictLoaderTests(unittest.TestCase):
    def test_anf_roundtrip_partial_domain(self):
        values = [12, 3, 17, 32, 45, 1, 88]
        self.assertEqual(base.anf(base.anf(values, 3), 3), values)

    def test_same_side_correction_and_fanout(self):
        values = [3 * (((x & 1) & (x >> 4)) ^ ((x >> 1) & 1 & (x >> 5))) for x in range(1219)]
        c = paired.build(values)
        self.assertEqual(c.operation_statistics().num_toffoli_like, 81)
        rng = np.random.default_rng(196)
        addr = rng.integers(0, 1219, size=256)
        z = rng.integers(0, 1 << 35, size=256)
        wires = km.array([km.q(j) for j in range(c.num_qubits)])
        sim = km.Simulator(batch_size=256, seed=196, counting_operations=False, debug_print=False)
        sim.clear_for_shot()

        def bits(words):
            return np.stack([((words >> i) & 1).astype(bool) for i in range(46)] +
                            [np.zeros(len(words), dtype=bool)]*(len(wires)-46))

        sim.write_across_shots(wires, bits(addr | (z << 11)))
        sim.do(c)
        expected = z ^ np.asarray(values)[addr]
        np.testing.assert_array_equal(sim.read_across_shots(wires), bits(addr | (expected << 11)))
        self.assertFalse(sim.read_phase_flipped_across_shots().any())
