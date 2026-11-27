"""G2: grow the expansion layer one cell at a time on one task type's A tasks (README §2.7, §3.6).

Usage:  python g2.py --kind T2 --seed 0     # -> results/g2/G2_T2_s0.json and W/G2_T2_s0.npy
        python g2.py --check                # incremental-kernel self-check

Each round: 16 candidates (8 random, 8 from training errors) are scored with a dual ridge
readout (lambda 1.0, bias included); the best is accepted only if its mean class-weighted
correctness gain on the scoring samples exceeds 2 standard errors. Stop after 20 empty rounds.
Gains are measured against the current cells at the sparsity the new layer will have,
k' = k_of(m + 1), so a step in k is not credited to (or blamed on) the candidate.
Adding one cell changes each sample's active set by at most one swap (the new cell in, the
k-th old cell out), so the kernel H H^T is updated in O(n^2) per candidate instead of rebuilt.
"""
from __future__ import annotations

import json
import sys
import time

import numpy as np
from scipy.linalg import cho_factor, cho_solve

from olf import (FANIN, GR, M, RESULTS, TYPES, k_of, load, odour_split, random_wiring, rng, tasks, top_k,
                 trials)

M0, N_RAND, N_ERR, PATIENCE, LAM = 20, 8, 8, 20, 1.0
OUT = RESULTS / "g2"


def growth_data(kind, seed):
    """z-scored inputs and A-task labels for the readout-train (5 trials/odour) and scoring samples."""
    R, sfr, _, classes, _ = load()
    Xt = trials(R, sfr, seed)
    Y = tasks(kind, seed, R, classes)[:25]
    tr, gr, _ = odour_split(seed)
    tr_od, sc_od = (np.arange(110), np.arange(110)) if kind == "T3" else (tr, gr)
    oa, os_ = np.repeat(tr_od, 5), np.repeat(sc_od, len(GR))
    Xa = Xt[oa, np.tile(np.arange(5), len(tr_od))]
    Xs = Xt[os_, np.tile(np.asarray(GR), len(sc_od))]
    mu, sd = Xa.mean(0), np.maximum(Xa.std(0), 1e-8)
    Ys = Y[:, os_].T
    pos, neg = Ys.sum(0), (~Ys).sum(0)
    wts = np.where(Ys, 0.5 / np.maximum(pos, 1), 0.5 / np.maximum(neg, 1))  # sums to balanced accuracy
    return (Xa - mu) / sd, (Xs - mu) / sd, np.where(Y[:, oa].T, 1.0, -1.0), Ys, wts


def cell_act(Za, Zs, c):
    """Activation of cell(s) c (rows, 0/1 over 24 inputs), z-scored on the training samples."""
    a, s = Za @ c.T, Zs @ c.T
    mu, sd = a.mean(0), np.maximum(a.std(0), 1e-8)
    return (a - mu) / sd, (s - mu) / sd


class Base:
    """Active sets with k' = k_of(m + 1) over the current m cells, the k'-th value v and its
    cell d per sample (where a new cell would push in), and the kernels incl. the bias term."""

    def __init__(self, Aa, As):
        m = Aa.shape[1]
        k = k_of(m + 1)
        self.A = np.vstack([Aa, As])
        self.n = len(Aa)
        if k <= m:
            H = top_k(self.A, k)
            idx = np.argpartition(-self.A, k - 1, axis=1)[:, k - 1]
            self.v, self.d = self.A[np.arange(len(self.A)), idx], idx
        else:  # every old cell stays, the new one is always active
            H, self.v, self.d = np.ones_like(self.A), np.full(len(self.A), -np.inf), np.full(len(self.A), -1)
        self.H = H
        self.K = H @ H[: self.n].T + 1.0

    def kernel_with(self, z):
        """Kernel rows (all samples) x cols (train) after adding a cell with activations z."""
        a = (z > self.v).astype(float)
        drop = a * (self.d >= 0)
        dd = np.maximum(self.d, 0)
        n = self.n
        hd = self.H[np.arange(len(z)), dd] * drop  # 1 if sample i drops a cell (always one of its own)
        # overlap' = overlap - [i drops a cell j has] - [j drops a cell i has] + [same dropped cell] + a_i a_j
        Gi = self.H[:n][:, dd].T * drop[:, None]           # (all, n): H[j, d_i]
        Gj = self.H[:, dd[:n]] * drop[None, :n]             # (all, n): H[i, d_j]
        same = (self.d[:, None] == self.d[None, :n]) * np.outer(hd, hd[:n])
        return self.K - Gi - Gj + same + np.outer(a, a[:n])


def ridge_correct(K, n, T, Ys):
    alpha = cho_solve(cho_factor(K[:n] + LAM * np.eye(n)), T)
    return (K[n:] @ alpha > 0) == Ys


def run(kind, seed, log=print, m_max=M):
    Za, Zs, T, Ys, wts = growth_data(kind, seed)
    g = rng(seed, "grow", TYPES.index(kind))
    W = random_wiring(seed)[:M0]
    Aa, As = cell_act(Za, Zs, W)
    m_stop, empty, steps = None, 0, []
    while len(W) < m_max:
        n = len(Za)
        base = Base(Aa, As)  # the baseline uses k' = k_of(m + 1) too, so a gain is the cell's alone (README §3.7)
        alpha = cho_solve(cho_factor(base.K[:n] + LAM * np.eye(n)), T)
        corr0 = (base.K[n:] @ alpha > 0) == Ys
        err = np.argwhere((base.K[:n] @ alpha > 0) != (T > 0))
        cands = np.zeros((N_RAND + N_ERR, 24))
        for i in range(N_RAND):
            cands[i, g.choice(24, FANIN, replace=False)] = 1
        for i in range(N_ERR):
            if len(err):
                s = err[g.integers(len(err)), 0]
                cands[N_RAND + i, np.argsort(-Za[s])[:FANIN]] = 1
            else:
                cands[N_RAND + i, g.choice(24, FANIN, replace=False)] = 1
        za, zs = cell_act(Za, Zs, cands)
        best = None
        for c in range(len(cands)):
            diff = (wts * (ridge_correct(base.kernel_with(np.concatenate([za[:, c], zs[:, c]])), n, T, Ys)
                           .astype(float) - corr0)).ravel()
            mean, se = diff.mean(), diff.std(ddof=1) / np.sqrt(diff.size)
            if mean > 2 * se and (best is None or mean > best[1]):
                best = (c, mean, se)
        if best is None:
            empty += 1
            if empty == PATIENCE:
                m_stop = len(W)
                break
            continue
        empty = 0
        c, mean, se = best
        W = np.vstack([W, cands[c]])
        Aa, As = np.hstack([Aa, za[:, [c]]]), np.hstack([As, zs[:, [c]]])
        steps.append({"m": len(W), "source": "rand" if c < N_RAND else "err", "gain": mean, "se": se})
        if len(W) % 50 == 0:
            log(f"{kind} s{seed} m={len(W)} gain={mean:.2e} se={se:.2e}")
    return W, {"m_stop": m_stop, "m": len(W), "steps": steps}


def self_check():
    """Incremental kernel == kernel rebuilt from scratch, for several m (k' == k and k' == k + 1)."""
    g = np.random.default_rng(0)
    for m in (20, 39, 40, 57):
        Aa, As, z = g.standard_normal((30, m)), g.standard_normal((12, m)), g.standard_normal(42)
        B = Base(Aa, As)
        H = top_k(np.hstack([np.vstack([Aa, As]), z[:, None]]), k_of(m + 1))
        assert np.array_equal(B.kernel_with(z), H @ H[:30].T + 1.0), m
    print("g2 self-check ok")


def main():
    self_check()
    a = sys.argv[1:]
    if not a or a[0] == "--check":
        return
    opt = dict(zip(a[::2], a[1::2]))
    kind, seed = opt["--kind"], int(opt["--seed"])
    t0 = time.time()
    W, res = run(kind, seed, lambda s: print(f"[{time.time() - t0:6.0f}s] {s}", flush=True))
    res["seconds"] = time.time() - t0
    (OUT / "W").mkdir(parents=True, exist_ok=True)
    np.save(OUT / "W" / f"G2_{kind}_s{seed}.npy", W.astype(np.int8))
    with open(OUT / f"G2_{kind}_s{seed}.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, indent=1)
    print(f"done {kind} s{seed}: m={res['m']} m_stop={res['m_stop']} {res['seconds']:.0f}s", flush=True)


if __name__ == "__main__":
    main()
