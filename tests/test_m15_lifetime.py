"""Exercise the native KMX lifetime scanner on small, known schedules."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


@unittest.skipUnless(shutil.which('g++'), 'requires g++ with C++20')
class LifetimeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.binary = Path(cls.tmp.name) / 'scan.exe'
        source = Path(__file__).resolve().parents[1] / 'experiments/exp-f184/scan.cpp'
        subprocess.run(['g++', '-std=c++20', source, '-o', cls.binary], check=True)

    def scan(self, text):
        path = self.binary.with_suffix('.kmx')
        path.write_text(text)
        return json.loads(subprocess.check_output([self.binary, path, '2', '4']))

    def test_release_and_reuse(self):
        r = self.scan('APPEND_TO_REGISTER q0 r0\nCCX q0 q1 q2\nHMR q2 b0\nCX q0 q3\n')
        self.assertEqual(r['histogram'], [1, 3, 0])
        self.assertEqual(r['first_peak_line'], 2)
        self.assertEqual(r['nonlinear'], 1)

    def test_nested_condition_and_inline_guard(self):
        for gate in ['PUSH_CONDITION if b1\nHMR q2 b0\nPOP_CONDITION', 'HMR q2 b0 if b1']:
            r = self.scan(f'X q2\n{gate}\nX q3\n')
            self.assertEqual(r['conditional_scratch_resets'], 1)
            self.assertEqual(r['peak_scratch'], 2)

    def test_bad_input(self):
        for text in ['X q4', 'POP_CONDITION', 'PUSH_CONDITION if b0']:
            with self.assertRaises(subprocess.CalledProcessError):
                self.scan(text)
