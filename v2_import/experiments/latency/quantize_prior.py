"""Fixed-precision re-solve of the 98-feature pure-prior 3-tick network.

The 98-feature LP solution is loaded from ``_v2_smoke/prior_lp_prune/result.json``
(produced by ``prune_prior_lp.py``).  The script then:

1. tests continuous LP feasibility under finite weight bounds;
2. rounds weights and thresholds to a quantization step ``q`` and replays;
3. when rounding fails, solves a mixed-integer LP with integer weights and an
   integer threshold (i.e. it re-solves under the quantization constraint instead
   of only rounding);
4. reports the accumulator width implied by the final weights.

``q`` is a quantization **step** (e.g. 0.1), not a bit count.  The bit width is
derived from the weight range and the accumulator magnitude.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from biointegrator.bench.tasks import ReadoutMode
from lp_prior_feasibility import build_network, lp_for_bit
from targeted_mult4 import MULTIPLIER, TARGETS, Feature, build_pool

RESULT = Path("_v2_smoke/prior_lp_prune/result.json")


def load_solution() -> tuple[list[Feature], np.ndarray, list[float]]:
    payload = json.loads(RESULT.read_text(encoding="utf-8"))
    features = [
        Feature(
            tuple(item["inputs"]),
            tuple(item["weights"]),
            float(item["threshold"]),
            tuple(0.0 for _ in range(len(MULTIPLIER.patterns))),
        )
        for item in payload["features"]
    ]
    # Recompute the feature vectors from the stored parameters.
    inputs = np.array([pattern[0] for pattern in MULTIPLIER.patterns], dtype=float)
    rebuilt: list[Feature] = []
    for item, feature in zip(payload["features"], features):
        weights = np.array(item["weights"], dtype=float)
        threshold = float(item["threshold"])
        vector = tuple(
            1.0 if inputs[row][list(item["inputs"])] @ weights >= threshold else 0.0
            for row in range(len(inputs))
        )
        rebuilt.append(Feature(tuple(item["inputs"]), tuple(weights), threshold, vector))
    weights = np.array(payload["readout_weights"], dtype=float)
    thetas = [float(value) for value in payload["thetas"]]
    return rebuilt, weights, thetas


def replay(features: list[Feature], weights: np.ndarray, thetas: list[float]) -> tuple[float, float, int]:
    network = build_network(features, weights, thetas)
    evaluation = MULTIPLIER.evaluate(
        network, ticks=3, readout_ticks=3, mode=ReadoutMode.ANY_TICK
    )
    return (
        float(evaluation.mean_bit_accuracy),
        float(evaluation.case_accuracy),
        network.n_synapses,
    )


def quantize(matrix: np.ndarray, thetas: list[float], q: float):
    return np.round(matrix / q) * q, [round(theta / q) * q for theta in thetas]


def milp_for_bit(
    features: list[Feature],
    bit: int,
    q: float,
    *,
    k_max: int,
    m_max: int,
    time_limit: float = 60.0,
) -> dict:
    matrix = np.array([feature.vector for feature in features], dtype=float).T
    targets = TARGETS[:, bit]
    n_features = matrix.shape[1]

    rows = []
    for row in range(matrix.shape[0]):
        if targets[row] >= 0.5:
            rows.append(np.concatenate([-matrix[row], [1.0]]))
        else:
            rows.append(np.concatenate([matrix[row], [-1.0]]))
    a = np.array(rows)
    constraint = LinearConstraint(
        a, -np.inf * np.ones(a.shape[0]), -np.ones(a.shape[0])
    )
    bounds = Bounds(
        lb=np.array([-k_max] * n_features + [1]),
        ub=np.array([k_max] * n_features + [m_max]),
    )
    result = milp(
        c=np.zeros(n_features + 1),
        constraints=constraint,
        integrality=np.ones(n_features + 1),
        bounds=bounds,
        options={"time_limit": time_limit},
    )
    if not result.success:
        return {"feasible": False, "message": result.message}
    integers = np.rint(result.x).astype(int)
    return {
        "feasible": True,
        "weights": integers[:n_features] * q,
        "theta": int(integers[-1]) * q,
        "max_units": int(np.abs(integers[:n_features]).max()),
        "theta_units": int(integers[-1]),
    }


def accumulator_report(weights: np.ndarray, q: float) -> dict:
    matrix = np.array([feature.vector for feature in FEATURES], dtype=float).T
    rows = []
    for bit in range(8):
        column = weights[:, bit]
        actual = float(np.abs(matrix @ column).max())
        worst = float(np.abs(column).sum())
        units = int(math.ceil(worst / q))
        bits = 1 + int(math.ceil(math.log2(units + 1))) if units > 0 else 1
        rows.append(
            {
                "bit": bit,
                "max_actual_abs": round(actual, 4),
                "worst_case_abs": round(worst, 4),
                "accumulator_units": units,
                "signed_bits": bits,
            }
        )
    return {
        "quantization_step": q,
        "output": rows,
        "hidden": {
            "max_fan_in": 4,
            "max_positive_sum": 4,
            "threshold_max": 3.5,
            "unsigned_bits": 3,
            "note": "prior hidden units have positive 1.0 input weights only",
        },
    }


def main() -> None:
    global FEATURES
    features, weights, thetas = load_solution()
    FEATURES = features
    print(f"loaded {len(features)} features, weights {weights.shape}", flush=True)
    bit_acc, case_acc, synapses = replay(features, weights, thetas)
    print(
        f"unquantized replay: bit={bit_acc:.4f} case={case_acc:.4f} synapses={synapses}",
        flush=True,
    )

    print("continuous LP with finite weight bounds:", flush=True)
    for bound in (0.5, 1.0, 2.0, 4.0, 8.0, 16.0, 32.0, 64.0):
        feasible = []
        for bit in range(8):
            result = lp_for_bit(features, bit, weight_bound=bound)
            feasible.append("Y" if result["feasible"] else "N")
        print(f"  W={bound}: {' '.join(feasible)}", flush=True)

    failing_q = None
    for q in (0.05, 0.1, 0.2, 0.25, 0.5, 1.0):
        rounded_weights, rounded_thetas = quantize(weights, thetas, q)
        bit_acc, case_acc, _ = replay(features, rounded_weights, rounded_thetas)
        print(
            f"q={q}: rounding -> bit={bit_acc:.4f} case={case_acc:.4f}",
            flush=True,
        )
        if case_acc < 1.0 and failing_q is None:
            failing_q = q

    q = failing_q if failing_q is not None else 0.5
    print(f"MILP re-solve at q={q} (rounding {'failed' if failing_q else 'held'}):", flush=True)
    milp_weights = np.zeros_like(weights)
    milp_thetas: list[float] = []
    for bit in range(8):
        result = milp_for_bit(
            features, bit, q, k_max=300, m_max=300, time_limit=60.0
        )
        if not result["feasible"]:
            print(f"  bit {bit}: MILP infeasible/timeout: {result['message']}", flush=True)
            return
        milp_weights[:, bit] = result["weights"]
        milp_thetas.append(result["theta"])
        print(
            f"  bit {bit}: max_units={result['max_units']} theta_units={result['theta_units']}",
            flush=True,
        )
    bit_acc, case_acc, synapses = replay(features, milp_weights, milp_thetas)
    print(
        f"MILP replay: bit={bit_acc:.4f} case={case_acc:.4f} synapses={synapses}",
        flush=True,
    )

    report = accumulator_report(milp_weights, q)
    out = Path("_v2_smoke/prior_lp_prune/quantized.json")
    out.write_text(
        json.dumps(
            {
                "quantization_step": q,
                "features": len(features),
                "synapses": synapses,
                "engine_bit": bit_acc,
                "engine_case": case_acc,
                "weights": milp_weights.tolist(),
                "thetas": milp_thetas,
                "accumulator": report,
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print(json.dumps(report["output"], indent=2), flush=True)
    print(f"saved {out}", flush=True)


if __name__ == "__main__":
    main()
