"""Week 2: every group on every task type, 1 / 5 / 20 training trials per odour, and the
pre-registered comparisons P1-P5 (task sheet 預先登記的判準; README §2.6, §3.6).

Usage:  python week2.py eval --seed 0    # -> results/week2/s0.json (needs results/g2/W/*)
        python week2.py summary          # -> results/week2.json and the tables
"""
from __future__ import annotations

import json
import sys

import numpy as np

from olf import (FANIN, M, RESULTS, TE, TYPES, Expansion, Identity, fit_eval, g3_probs, k_of, load,
                 odour_split, random_wiring, rng, tasks, trials, samples, TR, balanced_accuracy)

SEEDS, NS = range(10), (1, 5, 20)
ETA, EPOCHS = 0.03, 50  # results/week1.json
OUT = RESULTS / "week2"
A, B = slice(0, 25), slice(25, 50)


def g2_wiring(kind, seed):
    return np.load(RESULTS / "g2" / "W" / f"G2_{kind}_s{seed}.npy").astype(float)


def svm_eval(Xt, Y, train_od, n, test_od, test_trials):
    from sklearn.svm import SVC
    Xa, oa = samples(Xt, train_od, list(TR)[:n])
    Xb, ob = samples(Xt, test_od, test_trials)
    L = Identity(Xa)
    Fa, Fb = L(Xa), L(Xb)
    P = np.zeros((len(Xb), len(Y)), bool)
    for j, y in enumerate(Y):
        ya = y[oa]
        P[:, j] = SVC(kernel="rbf").fit(Fa, ya).predict(Fb) if ya.any() and not ya.all() else ya[0]
    return balanced_accuracy(P, Y[:, ob].T)


def eval_seed(seed):
    R, sfr, _, classes, rec = load()
    Xt = trials(R, sfr, seed)
    tr, _, te = odour_split(seed)
    W1 = random_wiring(seed)
    W3 = random_wiring(seed, "wiring_g3", p=g3_probs(rec)[0])
    W2 = {k: g2_wiring(k, seed) for k in TYPES}
    groups = {"G0": Identity, "G1": W1, "G3": W3}
    for k in TYPES:
        groups[f"G2_{k}"] = W2[k]
        m = len(W2[k])
        if m < M:
            groups[f"G1@{m}"], groups[f"G3@{m}"] = W1[:m], W3[:m]
    out = {"m": {k: len(W2[k]) for k in TYPES}}
    for ki, kind in enumerate(TYPES):
        Y = tasks(kind, seed, R, classes)
        modes = {"new_trial": (np.arange(110), np.arange(110))}
        if kind != "T3":
            modes["new_odour"] = (tr, te)
        for mi, (mode, (a, b)) in enumerate(modes.items()):
            for n in NS:
                for name, W in groups.items():
                    make = W if name == "G0" else (lambda Xa, W=W: Expansion(W, Xa))
                    g = rng(seed, "readout", 3, ki, mi, n)  # same sample order for every group: paired
                    out[f"{kind}|{mode}|{n}|{name}"] = fit_eval(make, Xt, Y, a, n, b, TE, ETA, EPOCHS, g).tolist()
                out[f"{kind}|{mode}|{n}|SVM"] = svm_eval(Xt, Y, a, n, b, TE).tolist()
        print(f"s{seed} {kind} done", flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / f"s{seed}.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f)


def summary():
    E = [json.loads((OUT / f"s{s}.json").read_text(encoding="utf-8")) for s in SEEDS]

    def score(s, kind, mode, name, half, n=5):
        e = E[s]
        if name.startswith(("G1@", "G3@")):  # at that seed's G2 size for this task type
            m = e["m"][name[3:]]
            name = name[:2] if m >= M else f"{name[:2]}@{m}"
        return 100 * np.mean(e[f"{kind}|{mode}|{n}|{name}"][half])

    def diff(spec_a, spec_b):
        return np.array([score(s, *spec_a) - score(s, *spec_b) for s in SEEDS])

    P = {}
    d = diff(("T1", "new_odour", "G0", B), ("T1", "new_odour", "G1", B))
    P["P1"] = (d, d.mean() >= -1 and (d >= -1).sum() >= 8)
    d = diff(("T2", "new_odour", "G2_T2", A), ("T2", "new_odour", "G1@T2", A))
    P["P2"] = (d, d.mean() >= 2 and (d > 0).sum() >= 8)
    d = diff(("T3", "new_trial", "G1@T3", B), ("T3", "new_trial", "G2_T3", B))
    P["P3"] = (d, d.mean() >= -1 and (d >= -1).sum() >= 8)
    d = diff(("T3", "new_trial", "G1", B), ("T3", "new_trial", "G0", B))
    P["P4"] = (d, d.mean() >= 5 and (d > 0).sum() >= 8)
    p5 = {g: np.array([score(s, "T2", "new_odour", g, B) for s in SEEDS]) for g in ("G1@T2", "G3@T2", "G2_T2")}
    out = {"P": {k: {"diffs": v[0].tolist(), "mean": float(v[0].mean()), "holds": bool(v[1])} for k, v in P.items()},
           "P5": {g: v.tolist() for g, v in p5.items()},
           "m": {k: [e["m"][k] for e in E] for k in TYPES}}
    for k, v in P.items():
        print(f"{k}: mean {v[0].mean():+.2f} [{v[0].min():+.2f}, {v[0].max():+.2f}] "
              f"{(v[0] > 0).sum()}/10 > 0 -> {'holds' if v[1] else 'fails'}")
    print("P5 (T2 B new odour):", {g: round(float(v.mean()), 1) for g, v in p5.items()})
    print("m_stop:", out["m"])
    # full table: mean over seeds, per task type / mode / half / n
    table = {}
    for key in E[0]:
        if key == "m":
            continue
        kind, mode, n, name = key.split("|")
        if "@" in name:
            continue
        for h, sl in (("A", A), ("B", B)):
            table[f"{kind}|{mode}|{h}|{n}|{name}"] = float(np.mean([100 * np.mean(e[key][sl]) for e in E]))
    for kind in TYPES:
        g2 = f"G2_{kind}"
        for mode in ("new_odour", "new_trial"):
            for h in "AB":
                row = {n: {g: round(table.get(f"{kind}|{mode}|{h}|{n}|{g}", np.nan), 1)
                           for g in ("G0", "G1", "G3", g2, "SVM")} for n in NS}
                if not np.isnan(row[5]["G0"]):
                    print(kind, mode, h, row)
    out["table"] = table
    out["cost"] = {"G1/G3 m=2000": {"synapses": M * FANIN, "active": k_of(M)},
                   **{f"G2_{k}": {"m_mean": float(np.mean(out["m"][k])),
                                  "synapses_mean": float(np.mean(out["m"][k])) * FANIN,
                                  "active_mean": float(np.mean([k_of(m) for m in out["m"][k]])),
                                  "grow_seconds_mean": float(np.mean(
                                      [json.loads((RESULTS / "g2" / f"G2_{k}_s{s}.json").read_text())["seconds"]
                                       for s in SEEDS]))} for k in TYPES}}
    with open(RESULTS / "week2.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "eval":
        eval_seed(int(a[2]))
    else:
        summary()
