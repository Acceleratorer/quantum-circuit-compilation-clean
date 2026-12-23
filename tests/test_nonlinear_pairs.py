import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


@unittest.skipUnless(shutil.which('g++'), 'requires g++ with C++20')
class NativeScan(unittest.TestCase):
    source = 'exp-f185/pairs.cpp'
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.binary = Path(cls.tmp.name) / 'pairs.exe'
        source = Path(__file__).resolve().parents[1] / 'experiments' / cls.source
        subprocess.run(['g++', '-std=c++20', source, '-o', cls.binary], check=True)

    def pairs(self, sequence):
        path = self.binary.with_suffix('.kmx')
        path.write_text(sequence)
        return json.loads(subprocess.check_output([self.binary, path]))['pairs']


class PairTests(NativeScan):
    def test_commuting_and_swapped_controls(self):
        self.assertEqual(self.pairs('CCX q0 q1 q2\nCX q0 q2\nCCX q1 q0 q2'), [[1, 3]])
        self.assertEqual(self.pairs('CCZ q0 q1 q2\nCZ q1 q2\nCCZ q2 q0 q1'), [[1, 3]])

    def test_barriers(self):
        for op in ['CX q2 q3', 'X q0', 'HMR q1 b0', 'Z q2', 'SWAP q0 q3', 'X q1 if b0']:
            self.assertEqual(self.pairs(f'CCX q0 q1 q2\n{op}\nCCX q0 q1 q2'), [], op)

    def test_guards_and_disjoint_pairs(self):
        gate = 'CCX q0 q1 q2'
        self.assertEqual(self.pairs(f'{gate}\n{gate} if b0'), [])
        self.assertEqual(self.pairs(f'{gate}\nPUSH_CONDITION if b0\n{gate}\nPOP_CONDITION'), [])
        self.assertEqual(self.pairs((gate + '\n') * 5), [[1, 2], [3, 4]])


class FactorTests(NativeScan):
    source = 'exp-f186/factor.cpp'

    def test_patterns(self):
        for k, (gate, other) in enumerate([
                ('CCX q0 q1 q2', 'CCX q1 q0 q3'),
                ('CCX q0 q2 q1', 'CCX q3 q0 q1'),
                ('CCZ q2 q1 q0', 'CCZ q1 q3 q0')]):
            self.assertEqual(self.pairs(f'{gate}\nX q4\n{other}'), [[1, 3, k, 0, 1, 2, 3]])
            self.assertFalse(self.pairs(f'{gate}\nX q0\n{other}'))
            self.assertFalse(self.pairs(f'{gate}\n{other} if b1'))

    def test_identity(self):
        for state in range(16):
            a, b, c, d = [(state >> i) & 1 for i in range(4)]
            t = a & b
            self.assertEqual((c ^ t, d ^ c ^ (c ^ t)), (c ^ t, d ^ t))
            self.assertEqual(b ^ (a & (c ^ d)), b ^ (a & c) ^ (a & d))
            self.assertEqual(a & b & (c ^ d), (a & b & c) ^ (a & b & d))
