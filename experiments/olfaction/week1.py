"""Week 1 (README §2.4, §2.5, task sheet 流程 6): delta-rule hyperparameters on G1 training
data, the T2 non-linearity pre-check, and the G1-vs-G1 noise floor -> results/week1.json.

Usage:  python week1.py            # all three stages, seeds 0-9 in parallel
"""
from __future__ import annotations

import json
from concurrent.futures import ProcessPoolExecutor
from itertools import product

import numpy as np

from olf import (RESULTS, TE, TYPES, Expansion, Identity, fit_eval, load, odour_split, random_wiring,
                 rng, self_check, tasks, trials)

SEEDS = range(10)
ETAS, EPOCHS = (0.01, 0.03, 0.1, 0.3, 1.0), (5, 20, 50)
A, B = slice(0, 25), slice(25, 50)
VAL = range(5, 20)  # validation trials inside the readout-train trials


def setup(seed):
    R, sfr, _, classes, _ = load()
    Y = {k: tasks(k, seed, R, classes) for k in TYPES}
    return trials(R, sfr, seed), Y, odour_split(seed), random_wiring(seed)


def g1(W):
    return lambda Xa: Expansion(W, Xa)


def grid_seed(seed):
    """Validation balanced accuracy of G1 for every (eta, epochs), A tasks, 5 trials/odour."""
    Xt, Y, (tr, _, _), W = setup(seed)
    out = {}
    for eta, ep in product(ETAS, EPOCHS):
        s = []
        for i, k in enumerate(TYPES):
            g = rng(seed, "readout", 0, i)
            if k == "T3":
                ba = fit_eval(g1(W), Xt, Y[k][A], np.arange(110), 5, np.arange(110), VAL, eta, ep, g)
            else:
                ba = fit_eval(g1(W), Xt, Y[k][A], tr[:44], 5, tr[44:], VAL, eta, ep, g)
            s.append(float(ba.mean()))
        out[f"{eta}_{ep}"] = s
    return out


def precheck_seed(seed, eta, ep):
    """T2 separability on the training odours: fit trials 0-4, score trials 5-19, all 50 tasks."""
    Xt, Y, (tr, _, _), W = setup(seed)
    return {name: float(fit_eval(make, Xt, Y["T2"], tr, 5, tr, VAL, eta, ep, rng(seed, "readout", 1)).mean())
            for name, make in (("G0", Identity), ("G1", g1(W)))}


def floor_seed(seed, eta, ep):
    """Main evaluation (5 trials/odour) for G1 and a second G1 with other random wiring."""
    Xt, Y, (tr, _, te), W = setup(seed)
    W2 = random_wiring(seed, "wiring_alt")
    out = {}
    for name, W_ in (("G1", W), ("G1_alt", W2)):
        for i, k in enumerate(TYPES):
            g = rng(seed, "readout", 2, i)
            if k == "T3":
                ba = fit_eval(g1(W_), Xt, Y[k], np.arange(110), 5, np.arange(110), TE, eta, ep, g)
            else:
                ba = fit_eval(g1(W_), Xt, Y[k], tr, 5, te, TE, eta, ep, g)
            out[f"{name}_{k}"] = {"A": float(ba[A].mean()), "B": float(ba[B].mean())}
    return out


def main():
    self_check()
    with ProcessPoolExecutor(5) as ex:
        grid = list(ex.map(grid_seed, SEEDS))
        score = {c: float(np.mean([np.mean(g[c]) for g in grid])) for c in grid[0]}
        # ties: fewer epochs first, then smaller eta
        best = max(sorted(score, key=lambda c: (int(c.split("_")[1]), float(c.split("_")[0]))),
                   key=lambda c: round(score[c], 6))
        eta, ep = float(best.split("_")[0]), int(best.split("_")[1])
        print("grid", {c: round(100 * v, 2) for c, v in score.items()}, "-> eta", eta, "epochs", ep, flush=True)
        pre = list(ex.map(precheck_seed, SEEDS, [eta] * 10, [ep] * 10))
        gap = 100 * (np.mean([p["G1"] for p in pre]) - np.mean([p["G0"] for p in pre]))
        print("T2 pre-check G1 - G0 =", round(gap, 2), "keep T2" if gap >= 5 else "FAIL", flush=True)
        floor = list(ex.map(floor_seed, SEEDS, [eta] * 10, [ep] * 10))
    RESULTS.mkdir(exist_ok=True)
    out = {"grid": grid, "grid_mean": score, "eta": eta, "epochs": ep, "precheck": pre,
           "precheck_gap_pts": gap, "floor": floor}
    with open(RESULTS / "week1.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=1)
    for k in TYPES:
        for h in "AB":
            d = 100 * np.array([fl[f"G1_{k}"][h] - fl[f"G1_alt_{k}"][h] for fl in floor])
            print(f"floor {k} {h}: G1 {100 * np.mean([fl[f'G1_{k}'][h] for fl in floor]):.1f}  "
                  f"diff {d.mean():+.2f} sd {d.std(ddof=1):.2f} [{d.min():+.2f}, {d.max():+.2f}]")


if __name__ == "__main__":
    main()
