from contextlib import redirect_stderr
import io
from pathlib import Path
import tempfile
import unittest

from src.tools.dqi_checkpoint import dispatch


class CheckpointTests(unittest.TestCase):
    def test_restart(self):
        tasks = [(i * 256, 2**250+i, 3+i) for i in range(3)]
        calls = []

        def worker(task):
            calls.append(task)
            if len(calls) == 2:
                raise InterruptedError
            return (0, 0, task[0], {'X': task[1]})

        with tempfile.TemporaryDirectory() as root, redirect_stderr(io.StringIO()):
            folder = Path(root)
            with self.assertRaises(InterruptedError):
                dispatch(folder, worker, tasks)
            (folder / '0001.partial').write_text('{')
            resumed = dispatch(folder, worker, tasks)
            self.assertEqual(calls, [tasks[0], tasks[1], tasks[1], tasks[2]])
            self.assertEqual(resumed, [worker(t) for t in tasks])
            self.assertEqual(dispatch(folder, self.fail, tasks), resumed)
            with self.assertRaisesRegex(ValueError, 'identity'):
                dispatch(folder, self.fail, [(0, 12, 3)])
