"""Continue the 44-column projection with extrapolation and a rank projection."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exp-210"))
from column_screen import prepare


def fit(archive, verifier_dir, output):
    _, params, _, _, _, _, gram, rhs, transform, initial, residual = prepare(archive, verifier_dir)
    b = initial @ initial.transpose(0, 2, 1)
    best = np.inf
    for step in range(1, 601):
        prev = b.copy()
        for k in range(9):
            local = rhs[k] - sum(gram[k] @ b @ gram[k].transpose(0, 2, 1)) + b[k]
            d, u = np.linalg.eigh(local)
            x = u[:, -44:] * np.sqrt(np.maximum(d[-44:], 0))
            b[k] = x @ x.T
        if step in (1, 41) or step % 50 == 0:
            err = residual(b)
            print(step, err, flush=True)
            if err < best:
                best = err
                d,u = np.linalg.eigh(b)
                w = np.linalg.solve(transform, u[:,:,-44:] * np.sqrt(np.maximum(d[:,None,-44:],0)))
                np.savez(output, W=w, error_2=err)
        if step >= 41:
            b += 0.75 * (b - prev)


if __name__ == "__main__":
    fit(*sys.argv[1:])
