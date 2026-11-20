"""L1-minimizing MILP re-solve of the bounded 211-feature prior.

The feasibility-only MILP at q=0.25 left every weight at the bound and a dense
readout.  This script minimizes the total absolute readout weight per product
bit:

    min  sum_j u_j
    s.t. u_j >=  k_j
         u_j >= -k_j
         classification constraints at quantization step q

Then it reports the total |k|, the readout nonzeros, the accumulator width, and
recycles hidden features whose weights are zero for every output.
"""

from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from biointegrator.bench.tasks import ReadoutMode
from lp_prior_feasibility import build_network
from targeted_mult4 import MULTIPLIER, TARGETS, Feature

RESULT = Path("_v2_smoke/prior_lp_bounded/result.json")
Q = 0.25
K_MAX = 16
M_MAX = 2000


def load_features() -> list[Feature]:
    payload = json.loads(RESULT.read_text(encoding="utf-8"))
    inputs = np.array([pattern[0] for pattern in MULTIPLIER.patterns], dtype=float)
    features = []
    for item in payload["features"]:
        weights = np.array(item["weights"], dtype=float)
        threshold = float(item["threshold"])
        vector = tuple(
            1.0 if inputs[row][list(item["inputs"])] @ weights >= threshold else 0.0
            for row in range(len(inputs))
        )
        features.append(
            Feature(tuple(item["inputs"]), tuple(weights), threshold, vector)
        )
    return features


def l1_for_bit(features: list[Feature], bit: int, time_limit: float = 120.0) -> dict:
    matrix = np.array([feature.vector for feature in features], dtype=float).T
    targets = TARGETS[:, bit]
    n = matrix.shape[1]

    rows = []
    rhs = []
    for index in range(matrix.shape[0]):
        row = np.zeros(2 * n + 1)
        if targets[index] >= 0.5:
            row[:n] = -matrix[index]
            row[n] = 1.0
        else:
            row[:n] = matrix[index]
            row[n] = -1.0
        rows.append(row)
        rhs.append(-1.0)
    for j in range(n):
        row = np.zeros(2 * n + 1)
        row[j] = 1.0
        row[n + 1 + j] = -1.0
        rows.append(row)
        rhs.append(0.0)
        row = np.zeros(2 * n + 1)
        row[j] = -1.0
        row[n + 1 + j] = -1.0
        rows.append(row)
        rhs.append(0.0)

    c = np.zeros(2 * n + 1)
    c[n + 1 :] = 1.0
    integrality = np.zeros(2 * n + 1)
    integrality[: n + 1] = 1.0
    bounds = Bounds(
        lb=np.array([-K_MAX] * n + [1] + [0] * n),
        ub=np.array([K_MAX] * n + [M_MAX] + [K_MAX] * n),
    )
    started = time.perf_counter()
    result = milp(
        c=c,
        constraints=LinearConstraint(np.array(rows), -np.inf * np.ones(len(rows)), np.array(rhs)),
        integrality=integrality,
        bounds=bounds,
        options={"time_limit": time_limit, "mip_rel_gap": 0.05},
    )
    if result.x is None:
        return {"feasible": False, "message": result.message}
    integers = np.rint(result.x[: n + 1]).astype(int)
    k = integers[:n]
    m = int(integers[n])
    for index in range(matrix.shape[0]):
        value = int(matrix[index] @ k) - m
        if targets[index] >= 0.5 and value < 1:
            return {"feasible": False, "message": "incumbent violates classification"}
        if targets[index] < 0.5 and value > -1:
            return {"feasible": False, "message": "incumbent violates classification"}
    return {
        "feasible": True,
        "optimal": bool(result.success),
        "weights": k,
        "theta_units": m,
        "l1_units": int(np.abs(k).sum()),
        "nonzero": int((k != 0).sum()),
        "seconds": round(time.perf_counter() - started, 2),
        "objective": float(result.fun),
    }


def main() -> None:
    features = load_features()
    print(f"features={len(features)} q={Q} K={K_MAX}", flush=True)

    weights_units = np.zeros((len(features), 8), dtype=int)
    theta_units: list[int] = []
    for bit in range(8):
        result = l1_for_bit(features, bit)
        if not result["feasible"]:
            print(f"bit {bit}: infeasible/timeout: {result['message']}", flush=True)
            return
        weights_units[:, bit] = result["weights"]
        theta_units.append(result["theta_units"])
        print(
            f"bit {bit}: L1={result['l1_units']} nonzero={result['nonzero']} "
            f"theta_units={result['theta_units']} optimal={result.get('optimal')} "
            f"{result['seconds']}s",
            flush=True,
        )

    weights = weights_units * Q
    thetas = [units * Q for units in theta_units]
    network = build_network(features, weights, thetas)
    evaluation = MULTIPLIER.evaluate(
        network, ticks=3, readout_ticks=3, mode=ReadoutMode.ANY_TICK
    )
    print(
        f"engine: bit={evaluation.mean_bit_accuracy:.4f} "
        f"case={evaluation.case_accuracy:.4f} neurons={network.n_neurons} "
        f"synapses={network.n_synapses}",
        flush=True,
    )

    matrix = np.array([feature.vector for feature in features], dtype=float).T
    for bit in range(8):
        units = np.abs(weights_units[:, bit]).sum()
        bits = 1 + math.ceil(math.log2(units + 1)) if units else 1
        actual = int(np.abs(matrix @ weights_units[:, bit]).max())
        print(
            f"acc bit {bit}: worst_units={units} actual_units={actual} "
            f"signed_bits={bits} theta={thetas[bit]:.2f}",
            flush=True,
        )

    used = sorted(
        set(np.where(np.any(weights_units != 0, axis=1))[0].tolist())
    )
    print(f"features with any nonzero readout: {len(used)} / {len(features)}", flush=True)
    if len(used) < len(features):
        reduced_features = [features[index] for index in used]
        reduced_weights = weights[used]
        reduced_network = build_network(reduced_features, reduced_weights, thetas)
        reduced_eval = MULTIPLIER.evaluate(
            reduced_network, ticks=3, readout_ticks=3, mode=ReadoutMode.ANY_TICK
        )
        print(
            f"recycled: features={len(reduced_features)} "
            f"neurons={reduced_network.n_neurons} "
            f"synapses={reduced_network.n_synapses} "
            f"bit={reduced_eval.mean_bit_accuracy:.4f} "
            f"case={reduced_eval.case_accuracy:.4f}",
            flush=True,
        )

    out = Path("_v2_smoke/prior_lp_bounded/l1.json")
    out.write_text(
        json.dumps(
            {
                "q": Q,
                "features": [{"inputs": list(f.inputs), "weights": list(f.weights), "threshold": f.threshold} for f in features],
                "weights_units": weights_units.tolist(),
                "theta_units": theta_units,
                "l1_units_total": int(np.abs(weights_units).sum()),
                "nonzero_readout": int((weights_units != 0).sum()),
                "features_used": len(used),
                "engine_bit": evaluation.mean_bit_accuracy,
                "engine_case": evaluation.case_accuracy,
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"saved {out}", flush=True)


if __name__ == "__main__":
    main()
