"""Regression tests for the four-wire low address representation."""

import unittest
from importlib import import_module

compiler = import_module("experiments.exp-f201.build")
stream = import_module("stream")


class LowEncodingTests(unittest.TestCase):
    def test_all_transitions_preserve_address_information(self):
        states, graph = stream.graph()
        self.assertEqual(len(states), 1605)
        for i, state in enumerate(states):
            self.assertEqual(
                len({tuple(x >> j & 1 for x in state) for j in range(8)}), 8
            )
            for j, (a, b, z) in graph[i].items():
                self.assertIn(i, graph[j])
                self.assertIn(z ^ (a & b), states[j])

    def test_basis_exchange_and_inverse(self):
        values = dict(zip(compiler.LOW, compiler.START))
        lines = []
        for target in ([240, 170, 136, 204 ^ 170], compiler.START):
            compiler.transform(lines, values, dict(zip(compiler.LOW, target)))
        replay = dict(zip(compiler.LOW, compiler.START))
        for gate in lines:
            op, a, b = gate.split()
            self.assertEqual(op, "CX")
            replay[int(b[1:])] ^= replay[int(a[1:])]
        self.assertEqual(replay, values)

    def test_phase_repair_on_an_address_product(self):
        lines = ["CCX q0 q1 q47"]
        cache = {0: 170, 1: 204, 47: 136}
        compiler.erase(lines, cache, [47], [0, 1], lambda value: value)
        self.assertEqual(cache[47], 0)
        self.assertEqual(compiler.prior.certify(lines, [0] * 35), 1)
