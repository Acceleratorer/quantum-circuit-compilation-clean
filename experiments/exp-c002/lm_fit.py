"""exp-c002: Gauss-Newton (Levenberg-Marquardt) fits and staged 7-bit rounding of chemistry factors.

Kaggle GPU script, one worker per run. L-BFGS stalls on this problem (shape_scan.py); here each
step solves the damped Gauss-Newton system by preconditioned CG in float32, while the loss, the
gradient and every acceptance test stay in float64. The idea of a CG-based LM fit with a C x C
block preconditioner comes from the CC0 dataset qweqasd/vqcc-dfthc-16x63x28-init; the code is ours.
Only error_2 is optimized. One-body rows, lambda_eff and loaders are outside this script.
"""
import glob, hashlib, json, os, subprocess, sys, time
from pathlib import Path

OUT = Path("/kaggle/working")
RETAINED_SHA = "8e7ed8f4ff8026f6b580470ccc80ffa3c16ea42cef5996cf2cc9f4bba5e08fd1"
# tag, shape_scan.py output to start from, continuous budget (s), rounding budget (s)
RUNS = [("22x63x19", "22x63x19-parent.npz", 3300, 0), ("9x127x45", "9x127x45-parent.npz", 700, 2600)]
FREEZE = [.2, .35, .5, .6, .68, .75, .8, .84, .875, .9, .92, .94, .955, .967, .976, .984, .99, .995, 1.0]


def find(pattern, sha=None):
    for path in sorted(glob.glob(f"/kaggle/input/**/{pattern}", recursive=True)):
        if sha is None or hashlib.sha256(Path(path).read_bytes()).hexdigest() == sha:
            return path
    raise SystemExit(f"missing input {pattern}")


def spd_inverse(a):
    """Batched Gauss-Jordan inverse of SPD blocks. torch.linalg.inv crashes in MAGMA on Kaggle's T4 image."""
    out, a = a, a.double().clone()
    for k in range(a.shape[-1]):
        pivot, row, col = a[..., k, k].clone(), a[..., k, :].clone(), a[..., :, k].clone()
        a -= col[..., :, None] * row[..., None, :] / pivot[..., None, None]
        a[..., k, :], a[..., :, k] = row / pivot[..., None], -col / pivot[..., None]
        a[..., k, k] = 1 / pivot
    return a.to(out.dtype)


class Problem:
    """Two-body model x[r,c] = sum_b w[r,b,c] dyad(u[r,b]), loss 0.5 * ||x^T x - T||^2."""

    def __init__(self, T, edges, n, dev):
        import torch
        self.t, self.n, self.edges, self.dev = torch, n, edges, dev
        self.T = torch.as_tensor(T, dtype=torch.float64, device=dev)
        self.i, self.j = torch.tril_indices(n, n, device=dev)
        self.s = torch.where(self.i == self.j, 1.0, 2.0 ** 0.5).double()

    def dyads(self, u):
        return u[..., self.i] * u[..., self.j] * self.s.to(u.dtype)

    def pull(self, z, u):
        """Gradient over u of sum_p z_p dyad(u)_p."""
        full = self.t.zeros(*z.shape[:-1], self.n, self.n, dtype=z.dtype, device=self.dev)
        z = z * self.s.to(z.dtype)
        full[..., self.i, self.j] = z
        full = full + full.transpose(-1, -2)
        return (full @ u[..., None])[..., 0]

    def forward(self, u, w):
        x = (w.transpose(1, 2) @ self.dyads(u)).flatten(0, 1)
        r = x.T @ x - self.T
        return x, r, 0.5 * float(r.square().sum())

    def decode(self, th, jac=False):
        t = self.t
        v = t.zeros(*th.shape[:-1], self.n, dtype=th.dtype, device=self.dev)
        v[..., 0] = 1
        d = t.zeros(*th.shape, self.n, dtype=th.dtype, device=self.dev) if jac else None
        cs, sn = t.cos(th), t.sin(th)
        for k, (a, b) in enumerate(self.edges):
            c, s, va, vb = cs[..., k], sn[..., k], v[..., a].clone(), v[..., b].clone()
            v[..., a], v[..., b] = c * va - s * vb, s * va + c * vb
            if jac:
                da, db = d[..., a].clone(), d[..., b].clone()
                d[..., a], d[..., b] = c[..., None] * da - s[..., None] * db, s[..., None] * da + c[..., None] * db
                d[..., k, a], d[..., k, b] = -s * va - c * vb, c * va - s * vb
        return (v, d) if jac else v

    def encode(self, u):
        t = self.t
        v, th = u.clone(), t.zeros(*u.shape[:-1], len(self.edges), dtype=u.dtype, device=self.dev)
        for k in range(len(self.edges) - 1, -1, -1):
            a, b = self.edges[k]
            th[..., k] = t.atan2(v[..., b], v[..., a])
            v[..., a], v[..., b] = t.hypot(v[..., a], v[..., b]), 0
        return th

    def lm(self, p, w, seconds, angles=False, free=None, cg=150, tol=0.03, lam=1e-3, log=None, max_steps=10 ** 9):
        """Minimize over (u, w), or over (angles, w) with a 0/1 mask of free angles."""
        t = self.t
        r_, b_, c_ = w.shape
        groups = t.arange(r_, device=self.dev)
        get = (lambda q: self.decode(q)) if angles else (lambda q: q)
        x, res, f = self.forward(get(p), w)
        t0, step, trace = time.time(), 0, []
        while time.time() - t0 < seconds and step < max_steps:
            step += 1
            if angles:
                u, jac = self.decode(p, jac=True)
                jac = jac * free[..., None]
            else:
                u, jac = p, None
            y = (2 * x @ res).reshape(r_, c_, -1)               # d loss / d x
            phi = self.dyads(u)
            gw, gu = phi @ y.transpose(1, 2), self.pull(w @ y, u)
            gp = (jac @ gu[..., None])[..., 0] if angles else gu - (gu * u).sum(-1, keepdim=True) * u
            # float32 Gauss-Newton operator
            u1, w1, x1, phi1 = u.float(), w.float(), x.float(), phi.float()
            jac1 = jac.float() if angles else None
            gram = x1 @ x1.T
            own = gram.reshape(r_, c_, r_, c_)[groups, :, groups, :]
            lead = phi1 @ x1.reshape(r_, c_, -1).transpose(1, 2)
            hw = 2 * (own[:, None] + lead[..., None] * lead[..., None, :])
            dw = hw.diagonal(dim1=-2, dim2=-1).clamp(min=1e-10)
            du = (4 * ((w1 @ own) * w1).sum(-1, keepdim=True)).clamp(min=1e-10)
            dp = (du * jac1.square().sum(-1)).clamp(min=1e-10) if angles else du.expand_as(u1)

            def tangent(q):
                return q * free.float() if angles else q - (q * u1).sum(-1, keepdim=True) * u1

            def operator(q, v):
                d = (q[..., None, :] @ jac1)[..., 0, :] if angles else q
                dphi = (u1[..., self.i] * d[..., self.j] + d[..., self.i] * u1[..., self.j]) * self.s.float()
                dx = (v.transpose(1, 2) @ phi1 + w1.transpose(1, 2) @ dphi).flatten(0, 1)
                z = (2 * ((x1 @ dx.T) @ x1 + gram @ dx)).reshape(r_, c_, -1)
                back = self.pull(w1 @ z, u1)
                back = (jac1 @ back[..., None])[..., 0] if angles else back
                return tangent(back), phi1 @ z.transpose(1, 2)

            ok = False
            for _ in range(8):
                inv = spd_inverse(hw + lam * t.diag_embed(dw))
                prec = lambda a, b: (tangent(a / ((1 + lam) * dp)), (inv @ b[..., None])[..., 0])
                xp, xw = t.zeros_like(gp, dtype=t.float32), t.zeros_like(w1)
                rp, rw = tangent(-gp.float()), -gw.float()
                zp, zw = prec(rp, rw)
                qp, qw, rz = zp, zw, (rp * zp).sum() + (rw * zw).sum()
                stop = tol ** 2 * rz
                for it in range(cg):
                    ap, aw = operator(qp, qw)
                    ap, aw = ap + lam * dp * qp, aw + lam * dw * qw
                    if angles:
                        ap = ap * free.float()
                    al = rz / ((qp * ap).sum() + (qw * aw).sum())
                    xp, xw, rp, rw = xp + al * qp, xw + al * qw, rp - al * ap, rw - al * aw
                    zp, zw = prec(rp, rw)
                    new = (rp * zp).sum() + (rw * zw).sum()
                    if it % 10 == 9 and not new > stop:
                        break
                    qp, qw, rz = zp + new / rz * qp, zw + new / rz * qw, new
                op, ow = operator(xp, xw)
                pred = -float((gp * xp).sum() + (gw * xw).sum() + 0.5 * ((op * xp).sum() + (ow * xw).sum()))
                p2 = p + xp.double()
                if not angles:
                    p2 = p2 / p2.norm(dim=-1, keepdim=True)
                w2 = w + xw.double()
                x2, res2, f2 = self.forward(get(p2), w2)
                if f2 < f:
                    ok, gain = True, (f - f2) / max(pred, 1e-300)
                    lam = max(lam * (0.4 if gain > 0.6 else 1 if gain > 0.25 else 3), 1e-7)
                    break
                lam = min(lam * 5, 1e4)
            if not ok:
                break
            drop, p, w, x, res, f = 1 - f2 / f, p2, w2, x2, res2, f2
            trace.append([step, round(time.time() - t0, 1), (2 * f) ** 0.5, it + 1, lam, gain])
            if log and (step <= 3 or step % 25 == 0):
                print(log, *trace[-1], flush=True)
            if drop < 1e-7:
                break
        return p, w, (2 * f) ** 0.5, trace

    def grad_check(self, u, w, seed=0):
        """Directional derivative of the loss against a central difference, in float64."""
        t = self.t
        g = t.Generator(device=self.dev).manual_seed(seed)
        th = self.encode(u)
        assert float((self.decode(th) - u).abs().max()) < 1e-10, "angle inversion"
        dt = t.randn(th.shape, generator=g, device=self.dev, dtype=t.float64)
        dw = t.randn(w.shape, generator=g, device=self.dev, dtype=t.float64) * w.abs().mean()
        v, jac = self.decode(th, jac=True)
        x, res, _ = self.forward(v, w)
        y = (2 * x @ res).reshape(w.shape[0], w.shape[2], -1)
        slope = float(((jac @ self.pull(w @ y, v)[..., None])[..., 0] * dt).sum()
                      + (self.dyads(v) @ y.transpose(1, 2) * dw).sum())
        h = 1e-6
        num = (self.forward(self.decode(th + h * dt), w + h * dw)[2]
               - self.forward(self.decode(th - h * dt), w - h * dw)[2]) / (2 * h)
        assert abs(slope - num) < 1e-4 * abs(num), (slope, num)

    def round_grid(self, u, w, unit, seconds, log=None, save=None):
        """Freeze angles onto the grid, nearest first, with an LM refit after every stage."""
        t = self.t
        th = self.encode(u)
        free, trace = t.ones_like(th), []
        for frac in FREEZE:
            dist = (th / unit - t.round(th / unit)).abs()
            dist[free == 0] = -1
            cut = dist.flatten().kthvalue(max(1, round(frac * dist.numel()))).values
            now = dist <= cut if frac < 1 else t.ones_like(dist, dtype=t.bool)
            th = t.where(now, t.round(th / unit) * unit, th)
            free[now] = 0
            th, w, err, steps = self.lm(th, w, seconds / len(FREEZE), angles=True, free=free)
            trace.append([frac, err, len(steps)])
            if log:
                print(log, "frozen", *trace[-1], flush=True)
            if save:
                save(th, w, free, trace)
        words = t.round(th / unit)
        assert float((words * unit - th).abs().max()) < 1e-9, "off the grid"
        return words.long(), w, trace


def worker(tag, start, fit_s, round_s):
    import numpy as np
    import torch
    dev = torch.device("cuda")
    sys.path.insert(0, str(Path(find("dfthcsos/verify.py")).parent.parent))
    from dfthcsos import verify
    from dfthcsos.scoreinfra.dfthc_math import reconstruct_u_vectors

    p = dict(np.load(find("submission.npz", RETAINED_SHA)))
    inputs, n = verify.load_inputs(p), 76
    i, j = np.tril_indices(n)
    sc = np.where(i == j, 1.0, np.sqrt(2.0))
    target = inputs.ref["tei"][i[:, None], j[:, None], i, j] * sc[:, None] * sc
    shift = np.outer(inputs.S[i, j] * sc, i == j)
    prob = Problem(target + (shift + shift.T) / 2, [tuple(map(int, e)) for e in p["tree_edges"]], n, dev)
    to = lambda a: torch.as_tensor(np.asarray(a, dtype=np.float64), device=dev)
    u0 = to(reconstruct_u_vectors(p["angle_words"] / 64, p["tree_edges"])[n:].reshape(9, 127, n))
    parent = (2 * prob.forward(u0, to(inputs.w))[2]) ** 0.5
    assert abs(parent - 0.0199986821) < 1e-7, parent
    d = np.load(find(start))
    u, w = to(d["U"]), to(d["w"])
    prob.grad_check(u, w)
    rec = dict(tag=tag, start=start, shape=list(w.shape), error_start=(2 * prob.forward(u, w)[2]) ** 0.5)
    print(tag, "start", rec["error_start"], flush=True)

    t0 = time.time()
    while time.time() - t0 < fit_s:         # checkpoint every ten minutes
        u, w, err, trace = prob.lm(u, w, min(600, fit_s - (time.time() - t0)), log=tag)
        rec.setdefault("fit", []).extend([[round(time.time() - t0)] + q for q in trace[::10] + trace[-1:]])
        rec["error_continuous"] = err
        np.savez_compressed(OUT / f"lm-{tag}.npz", U=u.cpu().numpy(), w=w.cpu().numpy())
        (OUT / f"lm-{tag}.json").write_text(json.dumps(rec))
        if not trace or len(trace) < 3:
            break
    print(tag, "continuous", rec["error_continuous"], flush=True)
    if round_s:
        words, wq, trace = prob.round_grid(u, w, np.pi / 64, round_s, log=tag)
        rec.update(rounding=trace, error_quantized=trace[-1][1])
        np.savez_compressed(OUT / f"lm-{tag}.npz", U=u.cpu().numpy(), w=w.cpu().numpy(),
                            words=(words % 128).cpu().numpy().astype(np.uint8), w_q=wq.cpu().numpy())
        (OUT / f"lm-{tag}.json").write_text(json.dumps(rec))


def smoke():
    """Small planted problem on the CPU: LM must recover it, and rounding must run end to end."""
    import torch
    torch.manual_seed(0)
    m = torch.randn(5, 45, 60, dtype=torch.float64)
    m = m @ m.transpose(1, 2)
    assert float((spd_inverse(m) @ m - torch.eye(45)).abs().max()) < 1e-8, "block inverse"
    n, dev = 8, torch.device("cpu")
    edges = [(k, k + 1) for k in range(n - 1)]
    u = torch.randn(2, 6, n, dtype=torch.float64)
    u, w = u / u.norm(dim=-1, keepdim=True), torch.randn(2, 6, 3, dtype=torch.float64)
    prob = Problem(torch.zeros(36, 36), edges, n, dev)
    x = (w.transpose(1, 2) @ prob.dyads(u)).flatten(0, 1)
    prob.T = x.T @ x
    prob.grad_check(u + 0, w * 1.1)
    v = u + 0.05 * torch.randn_like(u)
    v, w0 = v / v.norm(dim=-1, keepdim=True), w + 0.05 * torch.randn_like(w)
    before = (2 * prob.forward(v, w0)[2]) ** 0.5
    v, w1, err, trace = prob.lm(v, w0, 20, max_steps=60)
    words, wq, rounding = prob.round_grid(v, w1, torch.pi / 64, 15)
    direct = (2 * prob.forward(prob.decode(words.double() * (torch.pi / 64)), wq)[2]) ** 0.5
    naive = (2 * prob.forward(prob.decode(torch.round(prob.encode(v) / (torch.pi / 64)) * (torch.pi / 64)), w1)[2]) ** 0.5
    print("smoke start", before, "lm", err, "steps", len(trace), "naive", naive, "staged", direct)
    assert err < 1e-4 * before and abs(direct - rounding[-1][1]) < 1e-9 and direct < naive


if __name__ == "__main__":
    if sys.argv[1:] == ["smoke"]:
        smoke()
    elif len(sys.argv) > 1 and sys.argv[1].isdigit():
        worker(*RUNS[int(sys.argv[1])])
    else:
        src = OUT / "worker.py"
        src.write_text(Path(__file__).read_text())
        subprocess.run([sys.executable, str(src), "smoke"], check=True)
        procs = [subprocess.Popen([sys.executable, str(src), str(k)], env={**os.environ, "CUDA_VISIBLE_DEVICES": str(k)})
                 for k in range(len(RUNS))]
        codes = [q.wait() for q in procs]
        print("exit codes", codes, flush=True)
        sys.exit(max(map(abs, codes)))
