"""Common-pool comparison: grow (OMP) vs prune (backward elimination).

Both strategies use the same 618-feature pool:

* 504 small-fan-in threshold features over 2-4 input bits (this includes every
  partial product ``A_i AND B_j``);
* 114 wide fan-in-8 random threshold features as correction terms.

The readout solver (least squares + 0.5 threshold) and the ``T=3`` decoder are
identical.  Grow starts from the empty set and adds features by orthogonal
matching pursuit; prune starts from the full pool and removes features in
batches while the truth table stays 100% correct.

Run ``targeted_mult4.py`` for the pure-prior condition (it saturates at 97.6%)
and ``construct_mult4_readout.py`` for the 256-random-feature reference.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from biointegrator.bench.tasks import ReadoutMode
from targeted_mult4 import (
    MULTIPLIER,
    TARGETS,
    Feature,
    build_network,
    build_pool,
    grow,
    solve,
    synapse_count,
)


def hybrid_pool() -> list[Feature]:
    inputs = np.array([pattern[0] for pattern in MULTIPLIER.patterns], dtype=float)
    pool = build_pool()
    rng = np.random.default_rng(1)
    seen = {feature.vector for feature in pool}
    for _ in range(128):
        weights = rng.normal(0.0, 1.0, size=8)
        threshold = float(rng.uniform(0.2, 2.0))
        vector = tuple(
            1.0 if inputs[row] @ weights >= threshold else 0.0
            for row in range(len(inputs))
        )
        if vector in seen:
            continue
        seen.add(vector)
        pool.append(
            Feature(tuple(range(8)), tuple(float(w) for w in weights), threshold, vector)
        )
    return pool


def batch_prune(pool: list[Feature], batches: tuple[int, ...] = (64, 16, 4, 1)) -> list[Feature]:
    selected = list(range(len(pool)))
    for batch in batches:
        changed = True
        while changed:
            changed = False
            for start in range(len(selected) - batch, -1, -batch):
                trial = selected[:start] + selected[start + batch :]
                if not trial:
                    continue
                _solution, accuracy = solve([pool[index] for index in trial], TARGETS)
                if accuracy == 1.0:
                    selected = trial
                    changed = True
                    break
        print(f"  batch {batch:2d}: {len(selected)} features", flush=True)
    return [pool[index] for index in selected]


def report(name: str, features: list[Feature]) -> None:
    solution, accuracy = solve(features, TARGETS)
    hidden, readout = synapse_count(features, solution)
    network = build_network(features, solution)
    evaluation = MULTIPLIER.evaluate(
        network, ticks=3, readout_ticks=3, mode=ReadoutMode.ANY_TICK
    )
    print(
        f"{name}: features={len(features)} (wide={sum(1 for f in features if f.fan_in == 8)}) "
        f"neurons={network.n_neurons} synapses={hidden + readout} "
        f"static={accuracy:.4f} engine_bit={evaluation.mean_bit_accuracy:.4f} "
        f"engine_case={evaluation.case_accuracy:.4f}",
        flush=True,
    )


def main() -> None:
    pool = hybrid_pool()
    print(f"pool: {len(pool)} features", flush=True)

    print("grow (orthogonal matching pursuit):", flush=True)
    grown = grow(pool, TARGETS, max_features=240)
    report("grow", grown)

    print("prune (backward elimination from the full pool):", flush=True)
    pruned = batch_prune(pool)
    report("prune", pruned)


if __name__ == "__main__":
    main()
