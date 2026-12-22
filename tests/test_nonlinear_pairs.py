import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


@unittest.skipUnless(shutil.which('g++'), 'requires g++ with C++20')
class PairTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.binary = Path(cls.tmp.name) / 'pairs.exe'
        source = Path(__file__).resolve().parents[1] / 'experiments/exp-185/pairs.cpp'
        subprocess.run(['g++', '-std=c++20', source, '-o', cls.binary], check=True)

    def pairs(self, sequence):
        path = self.binary.with_suffix('.kmx')
        path.write_text(sequence)
        return json.loads(subprocess.check_output([self.binary, path]))['pairs']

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
