"""Boolean RCG surrogate of the 8-bit quantized MC_Maze ridge decoder.

The ridge decoder has 852 continuous features, so it is not a Boolean function.
This script takes the top-K features (K=10) by max |int8 weight|, binarizes each
feature, and synthesizes the sign of the quantized linear score for vx and vy.

It reports RCG gates/synapses/depth for this Boolean sign decoder.  It is not a
velocity RMSE benchmark; the RMSE is in `ridge_mc_maze_small.json`.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

TOP_K = 10
N = TOP_K
ROWS = 1 << N
OUT = Path("experiments/nlb/results")


def points(mask: int, value: int):
    free = (~mask) & ((1 << N) - 1)
    sub = free
    while True:
        yield value | sub
        if sub == 0:
            break
        sub = (sub - 1) & free


def maximal_cubes(error_set):
    cubes = set()
    for x in error_set:
        mask = (1 << N) - 1
        value = x
        changed = True
        while changed:
            changed = False
            for i in range(N):
                if not (mask >> i) & 1:
                    continue
                nm = mask & ~(1 << i)
                nv = value & nm
                if all(p in error_set for p in points(nm, nv)):
                    mask, value = nm, nv
                    changed = True
        cubes.add((mask, value))
    ordered = sorted(cubes, key=lambda c: (c[0].bit_count(), c[0], c[1]))
    kept = []
    for cube in ordered:
        if any((cube[0] & o[0]) == o[0] and (cube[1] & o[0]) == o[1] for o in kept):
            continue
        kept.append(cube)
    return kept


def cover(cubes, error_set):
    uncovered = set(error_set)
    selected = []
    cover_map = {c: set(points(*c)) & error_set for c in cubes}
    while uncovered:
        best = max(cubes, key=lambda c: (len(cover_map[c] & uncovered), -c[0].bit_count(), -c[0], -c[1]))
        gain = cover_map[best] & uncovered
        if not gain:
            break
        selected.append(best)
        uncovered -= gain
    return selected


def milp_cover(cubes, error_set):
    error = sorted(error_set)
    cover_map = [set(points(*c)) & error_set for c in cubes]
    rows = [[-1.0 if x in cover_map[i] else 0.0 for i in range(len(cubes))] for x in error]
    res = milp(
        c=np.ones(len(cubes)),
        constraints=LinearConstraint(np.array(rows), -np.inf * np.ones(len(rows)), -np.ones(len(rows))),
        integrality=np.ones(len(cubes)),
        bounds=Bounds(np.zeros(len(cubes)), np.ones(len(cubes))),
        options={"time_limit": 30.0},
    )
    if not res.success:
        return None
    return [cubes[i] for i, v in enumerate(res.x) if v > 0.5]


def main():
    data = np.load(OUT / "ridge_weights_mc_maze_small.npz")
    W = data["W_int"]
    b = data["b_int"]
    importance = np.abs(W).max(axis=1)
    top = np.argsort(importance)[-TOP_K:][::-1]
    print("top features", top.tolist(), "importance", importance[top].tolist(), flush=True)

    patterns = np.array([[(x >> i) & 1 for i in range(N)] for x in range(ROWS)], dtype=int)
    outputs = {}
    for j, name in enumerate(("vx", "vy")):
        score = patterns @ W[top, j] + b[j]
        labels = (score > 0).astype(int)
        outputs[name] = labels
        print(name, "positives", int(labels.sum()), "/", ROWS, flush=True)

    per_out = {}
    all_cubes = set()
    total_selected = 0
    for name, labels in outputs.items():
        error_set = {x for x in range(ROWS) if labels[x] == 1}
        cubes = maximal_cubes(error_set)
        greedy = cover(cubes, error_set)
        exact = milp_cover(cubes, error_set)
        selected = exact if exact is not None and len(exact) <= len(greedy) else greedy
        total_selected += len(selected)
        all_cubes.update(selected)
        fan = sum(c[0].bit_count() for c in selected)
        per_out[name] = {
            "error_size": len(error_set),
            "maximal_cubes": len(cubes),
            "greedy": len(greedy),
            "milp": len(exact) if exact is not None else None,
            "selected": len(selected),
            "cube_fan_in": fan,
            "covered_ok": set().union(*(set(points(*c)) for c in selected)) == error_set if selected else not error_set,
        }
        print(name, per_out[name], flush=True)

    unique = len(all_cubes)
    cube_syn = sum(c[0].bit_count() for c in all_cubes)
    or_syn = total_selected
    gates = unique + 2
    synapses = cube_syn + or_syn
    fan_in = {}
    for c in all_cubes:
        fan_in[c[0].bit_count()] = fan_in.get(c[0].bit_count(), 0) + 1

    payload = {
        "session": "MC_Maze small (DANDI 000140)",
        "boolean_surrogate": "sign of int8 quantized ridge score; top-10 features",
        "top_features": top.tolist(),
        "top_importance": importance[top].tolist(),
        "rows": ROWS,
        "outputs": per_out,
        "unique_cubes": unique,
        "total_selected": total_selected,
        "gates": gates,
        "neurons": N + unique + 2,
        "synapses": synapses,
        "depth": 3,
        "T_min": 3,
        "weight_bits": 1,
        "fan_in": dict(sorted(fan_in.items())),
    }
    (OUT / "rcg_mc_maze_sign.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(payload, indent=2), flush=True)


if __name__ == "__main__":
    main()
