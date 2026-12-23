"""exp-c002: joint u+w chemistry fits at cheaper shapes, then gradual 7-bit quantization.

Kaggle script. On GPUs the parent process starts one worker per queue; without a
GPU the queues run in turn on all CPU cores. push_cpu.py makes one-shape CPU kernels. Only error_2 is optimized here: one-body rows, W,
lambda_eff and loaders are outside this screen.
"""
import glob, hashlib, json, os, subprocess, sys, time
from pathlib import Path

OUT = Path("/kaggle/working")
STEP_BITS = 6                       # theta / pi = word / 2**6 at brot = 7
RETAINED_SHA = "8e7ed8f4ff8026f6b580470ccc80ffa3c16ea42cef5996cf2cc9f4bba5e08fd1"
FIT_S, QUANT_S = 1500, 700          # per-shape time budgets
# (R, B, C, init). The 9x127x45 row calibrates the method on the known shape.
QUEUES = [
    [(9, 63, 45, "parent"), (8, 63, 45, "parent")],
    [(9, 127, 45, "parent"), (9, 63, 63, "parent")],
]


def find(pattern):
    hits = sorted(glob.glob(f"/kaggle/input/**/{pattern}", recursive=True))
    if not hits:
        raise SystemExit(f"missing input {pattern}")
    return hits[0]


def retained_npz():
    """The team factorization, by hash: the competition sample has the same file name."""
    for path in glob.glob("/kaggle/input/**/submission.npz", recursive=True):
        if hashlib.sha256(Path(path).read_bytes()).hexdigest() == RETAINED_SHA:
            return path
    raise SystemExit("retained submission.npz not found")


def worker(queue):
    import numpy as np
    import torch
    torch.set_default_dtype(torch.float64)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if dev.type == "cpu":
        torch.set_num_threads(os.cpu_count())
    vdir = Path(find("dfthcsos/verify.py")).parent
    sys.path.insert(0, str(vdir.parent))
    from dfthcsos import verify
    from dfthcsos.scoreinfra.dfthc_math import reconstruct_u_vectors

    p = dict(np.load(retained_npz()))
    inputs = verify.load_inputs(p)
    edges = [tuple(map(int, e)) for e in p["tree_edges"]]
    n = 76
    i, j = np.tril_indices(n)
    sc = np.where(i == j, 1.0, np.sqrt(2.0))
    target = inputs.ref["tei"][i[:, None], j[:, None], i, j] * sc[:, None] * sc
    shift = np.outer(inputs.S[i, j] * sc, i == j)
    target = target + (shift + shift.T) / 2
    T = torch.tensor(target, device=dev)
    ev, V = torch.linalg.eigh(T)
    keep = ev.abs().argsort(descending=True)[:700]
    tail = float((ev.square().sum() - ev[keep].square().sum()).clamp(min=0).sqrt())
    ev, V = ev[keep], V[:, keep]
    t2 = float(ev.square().sum())
    I, J = torch.tensor(i, device=dev), torch.tensor(j, device=dev)
    S = torch.tensor(sc, device=dev)

    def factors(u, w):
        leaves = u[..., I] * u[..., J] * S
        return (w.transpose(1, 2) @ leaves).reshape(-1, len(i))

    def loss(u, w):                 # squared error against the rank-700 target
        x = factors(u, w)
        xv = x @ V
        return t2 + (x @ x.T).square().sum() - 2 * (xv.square() * ev).sum()

    def exact(u, w):                # error_2 against the full target
        with torch.no_grad():
            x = factors(u, w)
            return float(torch.linalg.norm(x.T @ x - T))

    def decode(theta):
        cols = [torch.zeros(theta.shape[:-1], device=dev) for _ in range(n)]
        cols[0] = torch.ones(theta.shape[:-1], device=dev)
        cs, sn = torch.cos(theta), torch.sin(theta)
        for k, (a, b) in enumerate(edges):
            pa, ch = cols[a], cols[b]
            cols[a] = cs[..., k] * pa - sn[..., k] * ch
            cols[b] = sn[..., k] * pa + cs[..., k] * ch
        return torch.stack(cols, -1)

    def encode(u):
        v = [u[..., k].clone() for k in range(n)]
        th = [None] * len(edges)
        for k in range(len(edges) - 1, -1, -1):
            a, b = edges[k]
            th[k] = torch.atan2(v[b], v[a])
            v[a], v[b] = torch.hypot(v[a], v[b]), torch.zeros_like(v[a])
        return torch.stack(th, -1)

    def lbfgs(params, f, seconds, mask=None):
        """Minimize f() over params until the budget or a stall; keep the best point."""
        start = time.time()
        best, best_p, trace, evals = float("inf"), None, [], 0

        def closure():
            nonlocal best, best_p, evals
            for q in params:
                q.grad = None
            value = f()
            value.backward()
            if mask is not None:
                params[0].grad.mul_(mask)
            evals += 1
            if float(value) < best:
                best, best_p = float(value), [q.detach().clone() for q in params]
            return value

        opt = torch.optim.LBFGS(params, lr=1, max_iter=50, history_size=40,
                                tolerance_grad=0, tolerance_change=0, line_search_fn="strong_wolfe")
        last = float("inf")
        while time.time() - start < seconds:
            opt.step(closure)
            trace.append([round(time.time() - start, 1), max(best, 0.0) ** 0.5])
            if len(trace) % 10 == 0:
                print("  ", evals, *trace[-1], flush=True)
            if not last - best > 1e-7 * abs(best):
                break
            last = best
        with torch.no_grad():
            for q, b in zip(params, best_p):
                q.copy_(b)
        return trace[:: max(1, len(trace) // 12)] + trace[-1:], evals

    u0 = reconstruct_u_vectors(p["angle_words"] / 64, p["tree_edges"])[n:].reshape(9, 127, n)
    U0 = torch.tensor(u0, device=dev)
    W0 = torch.tensor(np.asarray(inputs.w, dtype=np.float64), device=dev)
    e0 = exact(U0, W0)
    approx = max(float(loss(U0, W0)), 0) ** 0.5
    print(f"check parent error_2 {e0:.9f}, rank-700 {approx:.9f}, tail {tail:.6f}", flush=True)
    assert abs(e0 - 0.0199986821) < 1e-7
    th0 = encode(U0)
    assert float((decode(th0) - U0).abs().max()) < 1e-10, "angle inversion failed"

    def init(r, b, c, kind, gen):
        if kind == "random":
            u = torch.randn(r, b, n, device=dev, generator=gen)
            return u / u.norm(dim=-1, keepdim=True), 0.04 * torch.randn(r, b, c, device=dev, generator=gen)
        us, ws = [], []
        for q in range(r):
            g, copies = q % 9, len(range(q % 9, r, 9))
            strength = W0[g].norm(dim=1)
            if copies == 1:         # keep the heaviest leaves of the parent group
                idx = strength.argsort(descending=True)[:b]
            else:                   # split the parent group between its copies
                idx = torch.randperm(127, device=dev, generator=gen)[:b]
            m = W0[g][idx] @ W0[g][idx].T / (1 if copies == 1 else copies * b / 127 if copies * b > 127 else 1)
            d, vec = torch.linalg.eigh(m)
            k = min(b, c)
            w = torch.zeros(b, c, device=dev)
            w[:, :k] = vec[:, -k:] * d[-k:].clamp(min=0).sqrt()
            us.append(U0[g][idx]); ws.append(w + 1e-3 * torch.randn(b, c, device=dev, generator=gen))
        return torch.stack(us), torch.stack(ws)

    for r, b, c, kind in queue:
        tag = f"{r}x{b}x{c}-{kind}"
        gen = torch.Generator(device=dev).manual_seed(1002)
        u, w = init(r, b, c, kind, gen)
        s = 0.04
        rec = dict(shape=[r, b, c], init=kind, rows=n + r * b, error_init=exact(u, w))
        raw, wh = u.clone().requires_grad_(), (w / s).clone().requires_grad_()
        t = time.time()
        rec["fit_trace"], rec["fit_evals"] = lbfgs(
            [raw, wh], lambda: loss(raw / raw.norm(dim=-1, keepdim=True), wh * s), FIT_S)
        with torch.no_grad():
            u, w = raw / raw.norm(dim=-1, keepdim=True), wh * s
        rec.update(error_continuous=exact(u, w), fit_seconds=round(time.time() - t))
        print(tag, "continuous", rec["error_continuous"], "evals", rec["fit_evals"], flush=True)
        np.savez_compressed(OUT / f"{tag}.npz", U=u.cpu().numpy(), w=w.cpu().numpy())

        unit = np.pi / 2 ** STEP_BITS
        theta = encode(u)
        with torch.no_grad():
            naive = torch.round(theta / unit) * unit
        rec["error_rounded"] = exact(decode(naive), w)
        t = time.time()
        th, wh = theta.clone().requires_grad_(), (w / s).clone().requires_grad_()
        free = torch.ones_like(theta)
        rec["quant"] = []
        stages = [0.5, 0.75, 0.875, 0.94, 0.97, 0.985, 1.0]
        for frac in stages:         # freeze the angles nearest the grid, refit the rest
            with torch.no_grad():
                dist = (th / unit - torch.round(th / unit)).abs()
                dist[free == 0] = -1.0
                cut = dist.flatten().kthvalue(max(1, int(round(frac * dist.numel())))).values
                now = (dist <= cut) if frac < 1 else torch.ones_like(dist, dtype=torch.bool)
                th[now] = torch.round(th[now] / unit) * unit
                free[now] = 0.0
            if frac < 1:
                lbfgs([th, wh], lambda: loss(decode(th), wh * s), QUANT_S / len(stages), free)
            else:
                with torch.no_grad():
                    uq = decode(th)
                lbfgs([wh], lambda: loss(uq, wh * s), QUANT_S / len(stages))
            err = exact(decode(th.detach()), wh.detach() * s)
            rec["quant"].append([frac, err])
            print(tag, "frozen", frac, "error", err, flush=True)
        words = torch.round(th.detach() / unit).long()
        assert float((words * unit - th.detach()).abs().max()) < 1e-9
        rec.update(error_quantized=rec["quant"][-1][1], quant_seconds=round(time.time() - t))
        np.savez_compressed(OUT / f"{tag}.npz", U=u.cpu().numpy(), w=w.cpu().numpy(),
                            words=(words % 128).cpu().numpy().astype(np.uint8), w_q=(wh.detach() * s).cpu().numpy())
        (OUT / f"{tag}.json").write_text(json.dumps(rec, indent=1))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1].isdigit():
        worker(QUEUES[int(sys.argv[1])])
    else:
        import torch
        gpus = torch.cuda.device_count()
        print("gpus", gpus, "cpus", os.cpu_count(), flush=True)
        codes = []
        if gpus:
            # The saved copy is what the per-GPU workers run.
            src = OUT / "worker.py"
            src.write_text(Path(__file__).read_text())
            procs = [subprocess.Popen([sys.executable, str(src), str(k)],
                                      env={**os.environ, "CUDA_VISIBLE_DEVICES": str(k % gpus)})
                     for k in range(len(QUEUES))]
            codes = [q.wait() for q in procs]
        else:
            for queue in QUEUES:
                worker(queue)
        runs = [json.loads(f.read_text()) for f in sorted(OUT.glob("*x*x*.json"))]
        (OUT / "summary.json").write_text(json.dumps(runs, indent=1))
        print("exit codes", codes, flush=True)
        sys.exit(max(map(abs, codes), default=0))
