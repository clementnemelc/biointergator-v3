"""LP feasibility of the pure small-fan-in prior at T=3.

For each product bit, test whether a linear threshold over **all 504** prior
features can separate the 256 patterns:

    y = 1:  w . f(x) - theta >= margin
    y = 0:  w . f(x) - theta <= -margin

Two weight regimes:

* free: real ``w``, ``theta >= 0.5`` (the all-zero pattern forces ``theta > 0``);
* constrained: ``|w_j| <= W`` for W in a small sweep, ``theta >= 0.5``.

A feasible LP is a proof of representability; infeasibility is a proof that this
feature family cannot represent that bit with a linear threshold.  Every feasible
free solution is replayed in the spiking engine at ``T=3``.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from biointegrator.bench.tasks import ReadoutMode
from biointegrator.core.network import Network
from biointegrator.core.neuron import Role
from biointegrator.core.synapse import SynapseOrigin
from targeted_mult4 import MULTIPLIER, TARGETS, Feature, build_pool


def lp_for_bit(
    features: list[Feature],
    bit: int,
    *,
    weight_bound: float | None,
    margin: float = 1.0,
) -> dict:
    matrix = np.array([feature.vector for feature in features], dtype=float).T
    targets = TARGETS[:, bit]
    n_features = matrix.shape[1]

    rows = []
    rhs = []
    for row in range(matrix.shape[0]):
        if targets[row] >= 0.5:
            rows.append(np.concatenate([-matrix[row], [1.0]]))
            rhs.append(-margin)
        else:
            rows.append(np.concatenate([matrix[row], [-1.0]]))
            rhs.append(-margin)

    bounds = [(None, None)] * n_features + [(0.5, None)]
    if weight_bound is not None:
        bounds = [(-weight_bound, weight_bound)] * n_features + [(0.5, None)]

    result = linprog(
        c=np.zeros(n_features + 1),
        A_ub=np.array(rows),
        b_ub=np.array(rhs),
        bounds=bounds,
        method="highs",
    )
    if not result.success:
        return {"feasible": False, "status": result.status, "message": result.message}

    weights = result.x[:n_features]
    theta = float(result.x[-1])
    return {
        "feasible": True,
        "weights": weights,
        "theta": theta,
        "max_abs_weight": float(np.abs(weights).max()),
        "nonzero": int((np.abs(weights) > 1e-9).sum()),
    }


def build_network(
    features: list[Feature], weights: np.ndarray, thetas: list[float]
) -> Network:
    network = Network(seed=0, name="lp_prior_mult4")
    inputs = [
        network.add_neuron(0, Role.INPUT, threshold=0.5, label=f"In{i}")
        for i in range(8)
    ]
    hidden = [
        network.add_neuron(1, Role.HIDDEN, threshold=feature.threshold, label=f"F{i}")
        for i, feature in enumerate(features)
    ]
    outputs = [
        network.add_neuron(
            2, Role.OUTPUT, threshold=thetas[bit], label=f"Out{bit}"
        )
        for bit in range(8)
    ]
    for neuron, feature in zip(hidden, features):
        for index, weight in zip(feature.inputs, feature.weights):
            network.connect(
                inputs[index],
                neuron.id,
                abs(weight),
                delay=1,
                sign=1 if weight > 0 else -1,
                origin=SynapseOrigin.HANDWIRED,
            )
    for bit, output in enumerate(outputs):
        for index, neuron in enumerate(hidden):
            value = float(weights[index, bit]) if weights.ndim > 1 else float(weights[index])
            if abs(value) < 1e-9:
                continue
            network.connect(
                neuron.id,
                output.id,
                abs(value),
                delay=1,
                sign=1 if value > 0 else -1,
                origin=SynapseOrigin.HANDWIRED,
            )
    return network


def main() -> None:
    pool = build_pool()
    print(f"pool: {len(pool)} prior features", flush=True)

    free_solutions = []
    for bit in range(8):
        free = lp_for_bit(pool, bit, weight_bound=None)
        line = (
            f"bit {bit}: free={'YES' if free['feasible'] else 'NO'}"
        )
        if free["feasible"]:
            free_solutions.append(free)
            line += (
                f" max|w|={free['max_abs_weight']:.3f} theta={free['theta']:.3f} "
                f"nonzero={free['nonzero']}"
            )
        else:
            free_solutions.append(None)
            line += f" ({free['message']})"
        constrained = []
        for bound in (0.5, 1.0, 2.0, 4.0, 8.0):
            result = lp_for_bit(pool, bit, weight_bound=bound)
            constrained.append(f"W={bound}:{'Y' if result['feasible'] else 'N'}")
        print(line + " | " + " ".join(constrained), flush=True)

    if all(solution is not None for solution in free_solutions):
        weights = np.column_stack([solution["weights"] for solution in free_solutions])
        thetas = [float(solution["theta"]) for solution in free_solutions]
        network = build_network(pool, weights, thetas)
        evaluation = MULTIPLIER.evaluate(
            network, ticks=3, readout_ticks=3, mode=ReadoutMode.ANY_TICK
        )
        print(
            f"replay with per-bit thetas {['%.3f' % t for t in thetas]}: "
            f"bit={evaluation.mean_bit_accuracy:.4f} "
            f"case={evaluation.case_accuracy:.4f} neurons={network.n_neurons} "
            f"synapses={network.n_synapses}",
            flush=True,
        )
    else:
        print("not all bits are LP-feasible; no replay", flush=True)


if __name__ == "__main__":
    main()
