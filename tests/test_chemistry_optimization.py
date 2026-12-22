import unittest

import numpy as np

from src.chemistry.assignment import margins, spectrum
from src.chemistry.joint import descend
from src.chemistry.one_body import OneBody
from src.chemistry.rotations import best_pair, objective, rotate


class RotationTests(unittest.TestCase):
    def test_pair_minimum(self):
        w = np.random.default_rng(17).normal(size=(8, 2))
        gain, c, s = best_pair(*w.T)
        self.assertAlmostEqual(c*c + s*s, 1)
        transformed = w @ [[c, -s], [s, c]]
        self.assertAlmostEqual(objective(transformed), objective(w)-gain)
        for t in np.linspace(0, np.pi/2, 200):
            a, b = np.cos(t), np.sin(t)
            self.assertLessEqual(objective(transformed), objective(w @ [[a, -b], [b, a]])+1e-12)

    def test_gram(self):
        w = np.random.default_rng(5).normal(size=(12, 4))
        for candidate in (rotate(w[None])[0][0], descend(w)[0]):
            np.testing.assert_allclose(candidate @ candidate.T, w @ w.T, atol=1e-12)
            self.assertLess(objective(candidate), objective(w))

    def test_sparse(self):
        w = np.eye(4)
        np.testing.assert_array_equal(descend(w)[0], w)
        self.assertEqual(best_pair(np.zeros(3), np.zeros(3))[0], 0)


class GradientTests(unittest.TestCase):
    def test_smooth_region(self):
        rng = np.random.default_rng(15)
        x = rng.normal(size=(6, 4, 4)) * 0.02
        model = OneBody(np.diag([-2., -1., 1., 3.]), x + x.transpose(0, 2, 1),
                        np.eye(4), np.zeros(6), np.ones(6), 1.)
        h = np.ones(6)
        v = rng.normal(size=6)
        eps = 1e-6
        plus, minus = h + eps*v, h - eps*v
        np.testing.assert_array_equal(spectrum(model, plus)[-1], spectrum(model, minus)[-1])
        for func in (lambda z: model.evaluate(z), lambda z: margins(model, z)):
            fd = (func(plus)[0] - func(minus)[0])/(2*eps)
            np.testing.assert_allclose(func(h)[1] @ v, fd, atol=1e-6)
