"""MC_Maze (NLB) ridge decoding of hand velocity + 8-bit weight quantization.

Session: DANDI 000140 (MC_Maze small), sub-Jenkins ses-small train NWB.
Pipeline:
  1. bin spikes at 10 ms; lag features 0..5 bins (50 ms);
  2. ridge regression per hand-velocity axis;
  3. train/val split from NWB trial labels;
  4. float RMSE and 8-bit quantized RMSE.

The RCG step is a separate Boolean surrogate in `nlb_mc_maze_rcg.py`.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import h5py
import numpy as np

NWB = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(
    r"C:\Users\yolona\AppData\Local\Temp\mc_maze_small_train.nwb"
)
BIN = 0.010
LAGS = 6  # 0..5 bins = 0..50 ms
ALPHAS = (1.0, 10.0, 100.0, 1000.0)
OUT = Path("experiments/nlb/results")
OUT.mkdir(parents=True, exist_ok=True)


def load_session(path: Path):
    with h5py.File(path, "r") as f:
        spike_times = f["units/spike_times"][:]
        spike_index = f["units/spike_times_index"][:]
        vel = f["processing/behavior/hand_vel/data"][:]
        vel_ts = f["processing/behavior/hand_vel/timestamps"][:]
        starts = f["intervals/trials/start_time"][:]
        stops = f["intervals/trials/stop_time"][:]
        splits = f["intervals/trials/split"][:].astype(str)
    n_units = len(spike_index)
    bounds = np.concatenate([[0], spike_index])
    units = [spike_times[bounds[i]:bounds[i + 1]] for i in range(n_units)]
    return units, vel, vel_ts, starts, stops, splits


def main() -> None:
    units, vel, vel_ts, starts, stops, splits = load_session(NWB)
    duration = float(vel_ts[-1])
    edges = np.arange(0.0, duration + BIN, BIN)
    centers = 0.5 * (edges[:-1] + edges[1:])
    counts = np.zeros((len(units), len(centers)), dtype=np.float32)
    for i, times in enumerate(units):
        counts[i], _ = np.histogram(times, bins=edges)
    counts = counts.T  # bins x units

    target = np.column_stack([
        np.interp(centers, vel_ts, vel[:, 0]),
        np.interp(centers, vel_ts, vel[:, 1]),
    ]).astype(np.float32)

    split = np.full(len(centers), "none", dtype=object)
    for start, stop, label in zip(starts, stops, splits):
        split[(centers >= start) & (centers < stop)] = label

    # Lag features: feature at bin t is spike count at t-lag.
    features = []
    for lag in range(LAGS):
        shifted = np.zeros_like(counts)
        if lag == 0:
            shifted = counts
        else:
            shifted[lag:] = counts[:-lag]
        features.append(shifted)
    X = np.concatenate(features, axis=1).astype(np.float32)
    y = target

    train_mask = split == "train"
    val_mask = split == "val"
    X_train, X_val = X[train_mask], X[val_mask]
    y_train, y_val = y[train_mask], y[val_mask]
    print(f"bins={len(centers)} train={train_mask.sum()} val={val_mask.sum()} features={X.shape[1]}", flush=True)

    x_mean = X_train.mean(axis=0)
    x_std = X_train.std(axis=0)
    x_std[x_std < 1e-8] = 1.0
    y_mean = y_train.mean(axis=0)
    y_std = y_train.std(axis=0)
    Xtr = (X_train - x_mean) / x_std
    Xva = (X_val - x_mean) / x_std
    Ytr = (y_train - y_mean) / y_std

    results = []
    best = None
    for alpha in ALPHAS:
        gram = Xtr.T @ Xtr + alpha * np.eye(Xtr.shape[1], dtype=np.float32)
        W = np.linalg.solve(gram, Xtr.T @ Ytr)
        pred_val = (Xva @ W) * y_std + y_mean
        rmse_axes = np.sqrt(((pred_val - y_val) ** 2).mean(axis=0))
        rmse_all = float(np.sqrt(((pred_val - y_val) ** 2).sum(axis=1).mean()))
        results.append((alpha, rmse_axes.tolist(), rmse_all))
        print(f"alpha={alpha:g} rmse_x={rmse_axes[0]:.3f} rmse_y={rmse_axes[1]:.3f} rmse={rmse_all:.3f}", flush=True)
        if best is None or rmse_all < best[0]:
            best = (rmse_all, alpha, W)

    _, alpha, W = best
    W_phys = (W * y_std[None, :]) / x_std[:, None]
    b_phys = y_mean - x_mean @ W_phys
    pred_val = X_val @ W_phys + b_phys
    rmse_axes = np.sqrt(((pred_val - y_val) ** 2).mean(axis=0))
    rmse_all = float(np.sqrt(((pred_val - y_val) ** 2).sum(axis=1).mean()))

    # 8-bit symmetric per-output quantization (weights + bias share the scale).
    Wq = np.zeros_like(W_phys)
    bq = np.zeros_like(b_phys)
    scales = []
    for j in range(W_phys.shape[1]):
        scale = max(float(np.abs(W_phys[:, j]).max()), float(abs(b_phys[j]))) / 127.0
        scales.append(scale)
        Wq[:, j] = np.round(W_phys[:, j] / scale).astype(np.int16) * scale
        bq[j] = np.round(b_phys[j] / scale).astype(np.int16) * scale
    pred_q = X_val @ Wq + bq
    rmse_q_axes = np.sqrt(((pred_q - y_val) ** 2).mean(axis=0))
    rmse_q_all = float(np.sqrt(((pred_q - y_val) ** 2).sum(axis=1).mean()))

    W_int = np.zeros(W_phys.shape, dtype=np.int16)
    b_int = np.zeros(b_phys.shape, dtype=np.int16)
    for j in range(W_phys.shape[1]):
        W_int[:, j] = np.round(W_phys[:, j] / scales[j]).astype(np.int16)
        b_int[j] = np.round(b_phys[j] / scales[j]).astype(np.int16)
    np.savez(
        OUT / "ridge_weights_mc_maze_small.npz",
        W_phys=W_phys,
        b_phys=b_phys,
        W_int=W_int,
        b_int=b_int,
        scales=np.asarray(scales),
    )

    payload = {
        "session": str(NWB),
        "bin_ms": BIN * 1000,
        "lags": LAGS,
        "n_units": len(units),
        "n_bins": len(centers),
        "n_train": int(train_mask.sum()),
        "n_val": int(val_mask.sum()),
        "n_features": int(X.shape[1]),
        "ridge_alpha": alpha,
        "val_rmse_float": {"x": float(rmse_axes[0]), "y": float(rmse_axes[1]), "all": rmse_all},
        "val_rmse_int8": {"x": float(rmse_q_axes[0]), "y": float(rmse_q_axes[1]), "all": rmse_q_all},
        "baseline_std": {"x": float(y_val[:, 0].std()), "y": float(y_val[:, 1].std())},
        "quant_scales": scales,
        "alpha_sweep": [{"alpha": a, "rmse": r} for a, _axes, r in results],
        "weights_shape": list(W_phys.shape),
    }
    (OUT / "ridge_mc_maze_small.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(payload, indent=2), flush=True)


if __name__ == "__main__":
    main()
