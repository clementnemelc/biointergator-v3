"""Follow-up F evaluation: every group at every checkpoint, every task type, 1 / 5 / 20 trials.

Usage:  python evalf.py eval --seed 0 --m-max 2000   # -> results/f/eval/s0.json
        python evalf.py summary --m-max 2000         # -> results/f.json and the F3 verdicts
Readout streams are week2.py's (rng [seed, 5, 3, type, mode, n]), so G0 and G1 at m = 2,000
are the same fits as week 2 and every group is paired within a seed.
"""
from __future__ import annotations

import json
import sys

import numpy as np

from f import CHECKPOINTS, OUT
from olf import M, TE, TYPES, Expansion, Identity, fit_eval, g3_probs, load, odour_split, random_wiring, rng, tasks, trials

SEEDS, NS = range(10), (1, 5, 20)
ETA, EPOCHS = 0.03, 50
A, B = slice(0, 25), slice(25, 50)
GROWN = ("F2_T2", "F2_T3", "F1")


def eval_seed(seed, m_max):
    R, sfr, _, classes, rec = load()
    Xt = trials(R, sfr, seed)
    tr, _, te = odour_split(seed)
    W = {"G1": random_wiring(seed), "G3": random_wiring(seed, "wiring_g3", p=g3_probs(rec)[0])}
    W.update({g: np.load(OUT / "W" / f"{g}_s{seed}.npy").astype(float) for g in GROWN})
    groups = {"G0": Identity}
    for m in (c for c in CHECKPOINTS if c <= m_max):
        for g, w in W.items():
            assert len(w) >= m, (g, len(w), m)
            groups[f"{g}@{m}"] = w[:m]
    if m_max < M:
        groups[f"G1@{M}"] = W["G1"]
    out = {}
    for ki, kind in enumerate(TYPES):
        Y = tasks(kind, seed, R, classes)
        modes = {"new_trial": (np.arange(110), np.arange(110))}
        if kind != "T3":
            modes["new_odour"] = (tr, te)
        for mi, (mode, (a, b)) in enumerate(modes.items()):
            for n in NS:
                for name, w in groups.items():
                    make = w if name == "G0" else (lambda Xa, w=w: Expansion(w, Xa))
                    out[f"{kind}|{mode}|{n}|{name}"] = fit_eval(make, Xt, Y, a, n, b, TE, ETA, EPOCHS,
                                                               rng(seed, "readout", 3, ki, mi, n)).tolist()
        print(f"s{seed} {kind} done", flush=True)
    (OUT / "eval").mkdir(parents=True, exist_ok=True)
    with open(OUT / "eval" / f"s{seed}.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f)


def summary(m_max):
    E = [json.loads((OUT / "eval" / f"s{s}.json").read_text(encoding="utf-8")) for s in SEEDS]
    cps = [c for c in CHECKPOINTS if c <= m_max]

    def sc(kind, mode, name, half, n=5):
        return np.array([100 * np.mean(e[f"{kind}|{mode}|{n}|{name}"][half]) for e in E])

    def row(d, ok):
        return {"diffs": d.tolist(), "mean": float(d.mean()), "min": float(d.min()), "max": float(d.max()),
                "n_pos": int((d > 0).sum()), "holds": None if ok is None else bool(ok)}

    mm = m_max
    V = {}
    d = sc("T2", "new_odour", f"F2_T2@{mm}", A) - sc("T2", "new_odour", f"G1@{mm}", A)
    V["F-P2"] = row(d, d.mean() >= 2 and (d > 0).sum() >= 8)
    d = sc("T3", "new_trial", f"G1@{mm}", B) - sc("T3", "new_trial", f"F2_T3@{mm}", B)
    V["F-P3"] = row(d, d.mean() >= -1 and (d >= -1).sum() >= 8)
    curve = {m: sc("T3", "new_trial", f"F2_T3@{m}", B) - sc("T3", "new_trial", f"G1@{m}", B) for m in cps}
    d40, dmax = curve[40], curve[mm]
    e1 = (d40.mean() > 1 and (d40 > 0).sum() >= 8) and (abs(dmax.mean()) <= 1 and (np.abs(dmax) <= 1).sum() >= 8)
    V["F-E1"] = {"curve": {m: row(v, None) for m, v in curve.items()}, "holds": bool(e1)}
    d = sc("T2", "new_odour", f"F2_T2@{mm}", A) - sc("T2", "new_odour", f"F1@{mm}", A)
    V["F-E2a"] = row(d, d.mean() >= 2 and (d > 0).sum() >= 8)
    d = sc("T3", "new_trial", f"F2_T3@{mm}", B) - sc("T3", "new_trial", f"F1@{mm}", B)
    V["F-E2b"] = row(d, abs(d.mean()) <= 1 and (np.abs(d) <= 1).sum() >= 8)
    ref = "G1@2000" if f"T2|new_odour|5|G1@2000" in E[0] else f"G1@{M}"
    V["F-G1"] = {g: {kind: row(sc(kind, mode, f"{g}@{mm}", h) - sc(kind, mode, ref, h), None)
                     for kind, mode, h in (("T2", "new_odour", A), ("T3", "new_trial", B))}
                 for g in ("F2_T2", "F2_T3", "F1", "G3")}
    for k, v in V.items():
        if "diffs" in v:
            print(f"{k}: {v['mean']:+.2f} [{v['min']:+.2f}, {v['max']:+.2f}] {v['n_pos']}/10 > 0 -> {v['holds']}")
    print("F-E1 curve (F2_T3 - G1, T3 B):", {m: round(r["mean"], 2) for m, r in V["F-E1"]["curve"].items()},
          "->", V["F-E1"]["holds"])
    print("F-G1:", {g: {k: round(r["mean"], 2) for k, r in v.items()} for g, v in V["F-G1"].items()})
    table = {}
    for key in E[0]:
        kind, mode, n, name = key.split("|")
        for h, sl in (("A", A), ("B", B)):
            table[f"{kind}|{mode}|{h}|{n}|{name}"] = float(np.mean([100 * np.mean(e[key][sl]) for e in E]))
    neg = {}
    for g in ("F2_T2", "F2_T3", "F1"):
        runs = [json.loads((OUT / f"{g}_s{s}.json").read_text(encoding="utf-8")) for s in SEEDS]
        neg[g] = {m: {"neg": float(np.mean([np.mean([st["score"] < 0 for st in r["steps"] if st["m"] <= m]) for r in runs])),
                      "zero": float(np.mean([np.mean([st["score"] == 0 for st in r["steps"] if st["m"] <= m]) for r in runs])),
                      "err_source": float(np.mean([np.mean([st["source"] == "err" for st in r["steps"] if st["m"] <= m])
                                                   for r in runs]))}
                  for m in cps}
        neg[g]["seconds"] = [r["seconds"] for r in runs]
    with open(OUT.parent / "f.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump({"m_max": m_max, "verdicts": V, "table": table, "growth": neg}, f, indent=1)


if __name__ == "__main__":
    a = sys.argv[1:]
    opt = dict(zip(a[1::2], a[2::2]))
    if a[0] == "eval":
        eval_seed(int(opt["--seed"]), int(opt["--m-max"]))
    else:
        summary(int(opt["--m-max"]))
