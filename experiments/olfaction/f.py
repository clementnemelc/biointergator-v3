"""Follow-up F (README §5): grow to fixed checkpoints with no stopping rule.

Usage:  python f.py grow --group F2_T3 --seed 0 [--m-max 250]   # -> results/f/<group>_s<seed>.json, W/<group>_s<seed>.npy
        python f.py --check                                     # self-checks (task sheet F §5)
F2_T2 / F2_T3: G2's candidates and scoring (g2.py), but every round the best candidate is
accepted whatever its score. F1: same candidate sources without labels (the "error" half
wires to a random training sample's 6 largest inputs); accepts the candidate that raises the
participation ratio PR = (tr C)^2 / tr(C^2) of the expansion output on the readout-training
samples most. Cells are appended, so the first m rows of W are the layer at checkpoint m.
"""
from __future__ import annotations

import json
import sys
import time

import numpy as np

from g2 import LAM, M0, N_ERR, N_RAND, Base, cell_act, growth_data, self_check as g2_check
from olf import FANIN, RESULTS, k_of, random_wiring, rng, top_k
from scipy.linalg import cho_factor, cho_solve

CHECKPOINTS = (40, 100, 250, 500, 1000, 2000)
OUT = RESULTS / "f"
STREAM = {"F2_T2": (8, 1), "F2_T3": (8, 2), "F1": (9, 0)}  # rng [seed, 6, a, b]: separate from G2's stream


def pr_from_kernel(K):
    """Participation ratio from the (uncentred) Gram matrix H H^T of the samples."""
    n = len(K)
    P = np.eye(n) - 1.0 / n
    Kc = P @ K @ P
    return np.trace(Kc) ** 2 / (Kc * Kc).sum()


def pr_direct(H):
    C = np.cov(H, rowvar=False)
    return np.trace(C) ** 2 / (C * C).sum()


def candidates(g, Za, err_rows):
    """8 uniform random cells, 8 wired to the 6 largest inputs of a chosen training sample."""
    c = np.zeros((N_RAND + N_ERR, 24))
    for i in range(N_RAND):
        c[i, g.choice(24, FANIN, replace=False)] = 1
    for i in range(N_ERR):
        if len(err_rows):
            c[N_RAND + i, np.argsort(-Za[err_rows[g.integers(len(err_rows))]])[:FANIN]] = 1
        else:
            c[N_RAND + i, g.choice(24, FANIN, replace=False)] = 1
    return c


def grow(group, seed, data, m_max, log=print):
    """data = growth_data(kind, seed). F1 reads only data[0] (training inputs) — its labels are never touched."""
    Za, Zs, T, Ys, wts = data
    f1 = group == "F1"
    if f1:
        Zs = Zs[:0]
    g = np.random.default_rng([seed, 6, *STREAM[group]])
    W = random_wiring(seed)[:M0]
    Aa, As = cell_act(Za, Zs, W)
    n, steps, times, t0 = len(Za), [], {}, time.time()
    while len(W) < m_max:
        base = Base(Aa, As)
        if f1:
            err = np.arange(n)
        else:
            alpha = cho_solve(cho_factor(base.K[:n] + LAM * np.eye(n)), T)
            corr0 = (base.K[n:] @ alpha > 0) == Ys
            err = np.argwhere((base.K[:n] @ alpha > 0) != (T > 0))[:, 0]  # as in G2: weighted by tasks missed
        cands = candidates(g, Za, err)
        za, zs = cell_act(Za, Zs, cands)
        scores = []
        for c in range(len(cands)):
            K = base.kernel_with(np.concatenate([za[:, c], zs[:, c]]))
            if f1:
                scores.append((pr_from_kernel(K[:n] - 1.0), 0.0))
            else:
                corr = (K[n:] @ cho_solve(cho_factor(K[:n] + LAM * np.eye(n)), T) > 0) == Ys
                d = (wts * (corr.astype(float) - corr0)).ravel()
                scores.append((d.mean(), d.std(ddof=1) / np.sqrt(d.size)))
        c = int(np.argmax([s[0] for s in scores]))  # always accept exactly one
        W = np.vstack([W, cands[c]])
        Aa, As = np.hstack([Aa, za[:, [c]]]), np.hstack([As, zs[:, [c]]])
        steps.append({"m": len(W), "source": "rand" if c < N_RAND else "err", "score": scores[c][0], "se": scores[c][1]})
        if len(W) in CHECKPOINTS:
            times[len(W)] = time.time() - t0
            log(f"{group} s{seed} m={len(W)} {times[len(W)]:.0f}s")
    return W, {"group": group, "seed": seed, "m": len(W), "steps": steps, "seconds_at": times}


def self_check():
    g2_check()  # 1. incremental kernel == full recompute
    g = np.random.default_rng(1)
    for m in (20, 39, 57):  # 2. PR from the incremental kernel == PR from numpy on the full output
        Aa, z = g.standard_normal((30, m)), g.standard_normal(30)
        B = Base(Aa, Aa[:0])
        H = top_k(np.hstack([Aa, z[:, None]]), k_of(m + 1))
        a, b = pr_from_kernel(B.kernel_with(z) - 1.0), pr_direct(H)
        assert abs(a - b) <= 1e-9 * abs(b), (m, a, b)
    data = growth_data("T3", 0)
    for grp in ("F2_T3", "F1"):  # 3. exactly one accepted per round, score and source logged
        W, r = grow(grp, 0, data, M0 + 3, log=lambda s: None)
        assert len(W) == M0 + 3 and [s["m"] for s in r["steps"]] == [M0 + 1, M0 + 2, M0 + 3]
        assert all({"score", "source"} <= set(s) for s in r["steps"])
    # 4. F1 never reads labels: NaN labels give a bit-identical layer
    nan = (data[0], data[1], np.full_like(data[2], np.nan), np.zeros_like(data[3]), np.full_like(data[4], np.nan))
    Wa, ra = grow("F1", 0, data, M0 + 5, log=lambda s: None)
    Wb, rb = grow("F1", 0, nan, M0 + 5, log=lambda s: None)
    assert np.array_equal(Wa, Wb) and [s["score"] for s in ra["steps"]] == [s["score"] for s in rb["steps"]]
    print("f self-check ok")


def main():
    a = sys.argv[1:]
    self_check()
    if not a or a[0] == "--check":
        return
    opt = dict(zip(a[1::2], a[2::2]))
    group, seed, m_max = opt["--group"], int(opt["--seed"]), int(opt.get("--m-max", CHECKPOINTS[-1]))
    kind = "T3" if group == "F2_T3" else "T2"  # F1 ignores labels; T2's split = the 66 training odours
    t0 = time.time()
    W, res = grow(group, seed, growth_data(kind, seed), m_max,
                  log=lambda s: print(f"[{time.time() - t0:6.0f}s] {s}", flush=True))
    res["seconds"] = time.time() - t0
    (OUT / "W").mkdir(parents=True, exist_ok=True)
    np.save(OUT / "W" / f"{group}_s{seed}.npy", W.astype(np.int8))
    with open(OUT / f"{group}_s{seed}.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, indent=1)
    print(f"done {group} s{seed}: m={res['m']} {res['seconds']:.0f}s", flush=True)


if __name__ == "__main__":
    main()
