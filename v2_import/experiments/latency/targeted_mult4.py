"""Targeted 3-tick 4x4 multiplier: small fan-in threshold features + linear readout.

Candidate pool (the "arithmetic prior"):

* all threshold features over 2, 3 and 4 of the 8 input bits, weights 1.0,
  threshold ``k - 0.5`` for ``k = 1..fan_in``.  This includes every partial
  product ``A_i AND B_j`` (fan-in 2, threshold 1.5), every OR, and every
  majority/AND of a small input subset.

The hidden layer sits at depth 1, so the network has exactly the same serial
depth as the 256-random-feature construction: input -> hidden -> output,
``T = 3``.  The readout is one linear threshold per product bit, solved by least
squares and thresholded at 0.5.

Two structural strategies share the same pool and the same readout solver:

* **grow**: orthogonal matching pursuit, adding the feature that most reduces the
  readout residual, until the truth table is 100% correct;
* **prune**: backward elimination from the grown set, removing features while the
  truth table stays 100% correct.

The script reports feature count, synapse count (fan-in of selected features plus
nonzero readout weights), and verifies the result with the spiking engine at
``T=3``.
"""

from __future__ import annotations

import itertools
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from biointegrator.bench.tasks import ReadoutMode, multiplier_task
from biointegrator.core.network import Network
from biointegrator.core.neuron import Role
from biointegrator.core.synapse import SynapseOrigin


@dataclass(frozen=True)
class Feature:
    inputs: tuple[int, ...]
    weights: tuple[float, ...]
    threshold: float
    vector: tuple[float, ...]

    @property
    def fan_in(self) -> int:
        return len(self.inputs)

    @property
    def label(self) -> str:
        return f"n{self.fan_in}_thr{self.threshold}"


def build_pool() -> list[Feature]:
    bits = [tuple(int(v) for v in pattern[0]) for pattern in MULTIPLIER.patterns]
    pool: dict[tuple[float, ...], Feature] = {}
    for size in (2, 3, 4):
        for subset in itertools.combinations(range(8), size):
            for k in range(1, size + 1):
                threshold = k - 0.5
                vector = tuple(
                    1.0 if sum(bits[row][index] for index in subset) >= k else 0.0
                    for row in range(len(bits))
                )
                if vector in pool:
                    continue
                pool[vector] = Feature(subset, (1.0,) * size, threshold, vector)
    return list(pool.values())


def solve(features: list[Feature], targets: np.ndarray) -> tuple[np.ndarray, float]:
    matrix = np.array([feature.vector for feature in features], dtype=float).T
    solution, *_ = np.linalg.lstsq(matrix, targets, rcond=None)
    prediction = (matrix @ solution >= 0.5)
    accuracy = float((prediction == (targets >= 0.5)).mean())
    return solution, accuracy


def grow(pool: list[Feature], targets: np.ndarray, max_features: int = 320) -> list[Feature]:
    """Orthogonal matching pursuit over the shared pool."""
    matrix = np.array([feature.vector for feature in pool], dtype=float).T
    norms = (matrix**2).sum(axis=0)
    selected: list[int] = []
    residual = targets.copy()
    for step in range(1, max_features + 1):
        scores = ((matrix.T @ residual) ** 2).sum(axis=1) / np.maximum(norms, 1.0)
        if selected:
            scores[selected] = -1.0
        best = int(np.argmax(scores))
        selected.append(best)
        solution, accuracy = solve([pool[index] for index in selected], targets)
        if step % 20 == 0 or accuracy == 1.0:
            print(f"  grow step {step:3d}: features={len(selected)} accuracy={accuracy:.4f}", flush=True)
        if accuracy == 1.0:
            return [pool[index] for index in selected]
        residual = targets - matrix[:, selected] @ solution
    return [pool[index] for index in selected]


def prune(features: list[Feature], targets: np.ndarray) -> list[Feature]:
    """Backward elimination while the truth table stays 100% correct."""
    current = list(features)
    changed = True
    while changed:
        changed = False
        for index in range(len(current) - 1, -1, -1):
            trial = current[:index] + current[index + 1 :]
            if not trial:
                continue
            _solution, accuracy = solve(trial, targets)
            if accuracy == 1.0:
                current = trial
                changed = True
                print(f"  prune: removed feature, {len(current)} left", flush=True)
                break
    return current


def synapse_count(features: list[Feature], solution: np.ndarray) -> tuple[int, int]:
    hidden = sum(feature.fan_in for feature in features)
    readout = int((np.abs(solution) > 0.0).sum())
    return hidden, readout


def build_network(features: list[Feature], solution: np.ndarray) -> Network:
    network = Network(seed=0, name="targeted_mult4")
    inputs = [
        network.add_neuron(0, Role.INPUT, threshold=0.5, label=f"In{i}")
        for i in range(8)
    ]
    hidden = [
        network.add_neuron(1, Role.HIDDEN, threshold=feature.threshold, label=f"F{i}")
        for i, feature in enumerate(features)
    ]
    outputs = [
        network.add_neuron(2, Role.OUTPUT, threshold=0.5, label=f"Out{bit}")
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
            value = float(solution[index, bit])
            if value == 0.0:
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


MULTIPLIER = multiplier_task(4)
TARGETS = np.array([pattern[1] for pattern in MULTIPLIER.patterns], dtype=float)


def main() -> None:
    pool = build_pool()
    print(f"pool: {len(pool)} unique small-fan-in threshold features", flush=True)

    print("growing (orthogonal matching pursuit):", flush=True)
    grown = grow(pool, TARGETS)
    grown_solution, grown_accuracy = solve(grown, TARGETS)
    hidden, readout = synapse_count(grown, grown_solution)
    print(
        f"grown: features={len(grown)} hidden_synapses={hidden} readout={readout} "
        f"total={hidden + readout} accuracy={grown_accuracy:.4f}",
        flush=True,
    )

    print("pruning the grown set:", flush=True)
    pruned = prune(grown, TARGETS)
    pruned_solution, pruned_accuracy = solve(pruned, TARGETS)
    hidden, readout = synapse_count(pruned, pruned_solution)
    print(
        f"pruned: features={len(pruned)} hidden_synapses={hidden} readout={readout} "
        f"total={hidden + readout} accuracy={pruned_accuracy:.4f}",
        flush=True,
    )

    network = build_network(pruned, pruned_solution)
    evaluation = MULTIPLIER.evaluate(
        network, ticks=3, readout_ticks=3, mode=ReadoutMode.ANY_TICK
    )
    print(
        f"engine at T=3: bit={evaluation.mean_bit_accuracy:.4f} "
        f"case={evaluation.case_accuracy:.4f} layers={network.n_layers} "
        f"neurons={network.n_neurons} synapses={network.n_synapses}",
        flush=True,
    )


if __name__ == "__main__":
    main()
