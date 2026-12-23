"""exp-c002: exact coordinate descent of the 7-bit angle words, alternating with W refits.

Kaggle GPU script, one worker per run. A visit to a leaf prices every +-1 and +-2 change of
each of its 75 words with the exact finite-step change of error_2 squared, and takes the best.
Runs with keep_code=True never change word6 xor word5, the quadrant code that depends only on
the row address mod 16 in the retained table (exp-278) and helps keep its loaders cheap.
Only error_2 is optimized. One-body rows, lambda_eff and loaders are outside this script.
"""
import glob, hashlib, json, os, subprocess, sys, time
from pathlib import Path

OUT = Path("/kaggle/working")
RETAINED_SHA = "8e7ed8f4ff8026f6b580470ccc80ffa3c16ea42cef5996cf2cc9f4bba5e08fd1"
BUDGET_S, REFIT_S = 2400, 15
# (tag, start, keep_code). "retained" is the submitted table; others are shape_scan.py outputs.
RUNS = [("retained-code", "retained", True), ("scan-9x127x45", "9x127x45-parent.npz", False)]


def find(pattern, sha=None):
    for path in sorted(glob.glob(f"/kaggle/input/**/{pattern}", recursive=True)):
        if sha is None or hashlib.sha256(Path(path).read_bytes()).hexdigest() == sha:
            return path
    raise SystemExit(f"missing input {pattern}")


def worker(tag, start, keep_code):
    import numpy as np
    import torch
    torch.set_default_dtype(torch.float64)
    dev = torch.device("cuda")
    sys.path.insert(0, str(Path(find("dfthcsos/verify.py")).parent.parent))
    from dfthcsos import verify

    p = dict(np.load(find("submission.npz", RETAINED_SHA)))
    inputs = verify.load_inputs(p)
    edges = [tuple(map(int, e)) for e in p["tree_edges"]]
    n = 76
    i, j = np.tril_indices(n)
    sc = np.where(i == j, 1.0, np.sqrt(2.0))
    target = inputs.ref["tei"][i[:, None], j[:, None], i, j] * sc[:, None] * sc
    shift = np.outer(inputs.S[i, j] * sc, i == j)
    T = torch.tensor(target + (shift + shift.T) / 2, device=dev)
    I, J, S = (torch.tensor(a, device=dev) for a in (i, j, sc))

    def decode(words):
        theta = words.double() * (np.pi / 64)
        cols = [torch.zeros(theta.shape[:-1], device=dev) for _ in range(n)]
        cols[0] = torch.ones(theta.shape[:-1], device=dev)
        cs, sn = torch.cos(theta), torch.sin(theta)
        for k, (a, b) in enumerate(edges):
            pa, ch = cols[a], cols[b]
            cols[a], cols[b] = cs[..., k] * pa - sn[..., k] * ch, sn[..., k] * pa + cs[..., k] * ch
        return torch.stack(cols, -1)

    def dyads(u):
        return u[..., I] * u[..., J] * S

    if start == "retained":
        words = torch.tensor(p["angle_words"][n:].astype(np.int64), device=dev).reshape(9, 127, 75)
        w = torch.tensor(np.asarray(inputs.w, dtype=np.float64), device=dev)
    else:
        q = np.load(find(start))
        words = torch.tensor(q["words"].astype(np.int64), device=dev)
        w = torch.tensor(q["w_q"], device=dev)
    r, b, c = w.shape

    def residual(leaves, w):
        x = w.transpose(1, 2) @ leaves
        flat = x.reshape(-1, len(i))
        return x, flat.T @ flat - T

    def refit(leaves, w, seconds):
        s, t0, best = 0.04, time.time(), [float("inf"), w]
        wh = (w / s).clone().requires_grad_()
        opt = torch.optim.LBFGS([wh], lr=1, max_iter=25, history_size=30, tolerance_grad=0,
                                tolerance_change=0, line_search_fn="strong_wolfe")

        def closure():
            wh.grad = None
            value = residual(leaves, wh * s)[1].square().sum()
            value.backward()
            if float(value) < best[0]:
                best[:] = float(value), wh.detach().clone() * s
            return value
        while time.time() - t0 < seconds:
            opt.step(closure)
        return best[1]

    code = lambda a: ((a >> 6) ^ (a >> 5)) & 1
    moves = torch.zeros(300, 75, dtype=torch.int64, device=dev)
    for m, d in enumerate((1, -1, 2, -2)):
        moves[m * 75 + torch.arange(75), torch.arange(75)] = d
    leaves = dyads(decode(words))
    x, res = residual(leaves, w)
    err = float(res.norm())
    print(tag, "start", err, flush=True)
    if start == "retained":
        assert abs(err - 0.0199986821) < 1e-7
    trace, t0, sweep = [[0, 0, 0, err]], time.time(), 0
    gen = torch.Generator(device=dev).manual_seed(1002)
    while time.time() - t0 < BUDGET_S:
        sweep += 1
        loss, taken = err ** 2, 0
        res32 = res.float()
        for flat in torch.randperm(r * b, device=dev, generator=gen).tolist():
            g, k = divmod(flat, b)
            cand = (words[g, k] + moves) % 128
            diff = dyads(decode(cand)) - leaves[g, k]
            y, s = w[g, k] @ x[g], w[g, k].square().sum()
            dd, dy, yy, ry = diff.square().sum(1), diff @ y, y.square().sum(), res @ y
            f = diff.float()
            quad = ((f @ res32) * f).sum(1).double()
            rest = 4 * (diff @ ry) + 2 * dd * yy + 2 * dy ** 2 + 4 * s * dd * dy + (s * dd) ** 2
            gain = rest + 2 * s * quad
            if keep_code:
                same = (code(cand) == code(words[g, k])).all(1)
                gain = torch.where(same, gain, torch.inf)
            m = int(gain.argmin())
            d = diff[m]
            change = float(rest[m] + 2 * s * (d @ (res @ d)))    # float64 check of the winner
            if not change < -1e-13:
                continue
            words[g, k] = cand[m]
            leaves[g, k] += d
            x[g] += w[g, k][:, None] * d
            up = torch.outer(d, y + 0.5 * s * d)
            res += up + up.T
            res32 = res.float()
            loss += change
            taken += 1
        leaves = dyads(decode(words))
        x, res = residual(leaves, w)
        direct = float(res.norm())
        assert abs(direct ** 2 - loss) < 1e-9, (direct ** 2, loss)
        w = refit(leaves, w, REFIT_S)
        x, res = residual(leaves, w)
        err = float(res.norm())
        trace.append([sweep, round(time.time() - t0), taken, direct, err])
        print(tag, *trace[-1], flush=True)
        np.savez_compressed(OUT / f"grid-{tag}.npz", words=words.cpu().numpy().astype(np.uint8), w=w.cpu().numpy())
        (OUT / f"grid-{tag}.json").write_text(json.dumps(
            dict(tag=tag, start=start, keep_code=keep_code, shape=[r, b, c],
                 columns=["sweep", "seconds", "moves", "error_after_moves", "error_after_refit"], trace=trace)))
        if taken == 0:
            break


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1].isdigit():
        worker(*RUNS[int(sys.argv[1])])
    else:
        src = OUT / "worker.py"
        src.write_text(Path(__file__).read_text())
        procs = [subprocess.Popen([sys.executable, str(src), str(k)], env={**os.environ, "CUDA_VISIBLE_DEVICES": str(k)})
                 for k in range(len(RUNS))]
        codes = [q.wait() for q in procs]
        print("exit codes", codes, flush=True)
        sys.exit(max(map(abs, codes)))
