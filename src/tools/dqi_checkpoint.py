"""Checkpoint the official DQI batch dispatcher on Windows, using default arguments."""
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]



def digest(path):
    with open(path, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def dispatch(folder, fn, tasks):
    folder.mkdir(parents=True, exist_ok=True)
    results = []
    for i, task in enumerate(tasks):
        file = folder / f'{i:04}.json'
        if file.exists():
            entry = json.loads(file.read_text())
            if entry['task'] != list(task):
                raise ValueError(f'Unexpected batch identity at {file}')
            result = tuple(entry['result'])
        else:
            result = fn(task)
            staged = file.with_suffix('.partial')
            staged.write_text(json.dumps(dict(task=task, result=result)))
            staged.replace(file)
        results.append(result)
        if i % 10 == 0 or i+1 == len(tasks):
            print(f'{i+1}/{len(tasks)}', file=sys.stderr, flush=True)
    return results


if __name__ == '__main__':
    sys.path.insert(0, str(ROOT / 'data/verifiers/dqi'))
    import verify_submission_dqi as verifier
    path = Path(sys.argv[1]).resolve()
    key = [digest(path), digest(verifier.__file__), version('kickmix'), version('numpy'),
           sys.version, 'default-dqi-256']
    folder = ROOT / 'tmp/dqi-checkpoints' / hashlib.sha256(json.dumps(key).encode()).hexdigest()
    verifier._run_parallel = lambda fn, tasks, max_workers: dispatch(folder, fn, tasks)
    sys.argv = [verifier.__file__, str(path)]
    verifier.main()
