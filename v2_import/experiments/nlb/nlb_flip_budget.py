"""Decoder error -> decision flip budget for the NLB ridge decoder.

Why this is analytic instead of measured
----------------------------------------
The NWB is on disk (``experiments/nlb_regression/data/mc_maze_small_train.nwb``)
but this runtime has no ``h5py``, so the session cannot be re-read. Everything
below is reconstructed from the stored summary statistics:

* ``baseline_std``  -- std of the validation targets (``s``)
* ``val_rmse_*``    -- root-mean-square error of the decoder (``rmse``)

For a linear model with an intercept fitted on the same target,
``R^2 = corr(y, y_hat)^2``, so

    rho   = sqrt(R^2) = sqrt(1 - (rmse / s)^2)
    s_hat = rho * s

which fixes the joint distribution of ``(truth, prediction)`` under a Gaussian
assumption. That is enough to compute every decision-flip rate in closed form.

Model assumptions (all stated in the report, none of them proven here)
---------------------------------------------------------------------
1. ``(y, y_hat)`` is jointly Gaussian per time bin.
2. Residuals carry no bias: ``rmse^2 = var(y - y_hat)``.
3. Time bins are independent (hence the averaging results are optimistic for
   the time-constant case and exact for the time-varying case).

Run from the repository root::

    python experiments/nlb/nlb_flip_budget.py
"""

from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

RNG = np.random.default_rng(0)
N = 2_000_000

ROOT = pathlib.Path(__file__).resolve().parents[2]
RESULTS = ROOT / "experiments" / "nlb" / "results" / "ridge_mc_maze_small.json"


def main() -> None:
    stats = json.loads(RESULTS.read_text(encoding="utf-8"))

    axes: dict[str, tuple[float, float, float, float]] = {}
    print("=" * 76)
    print("1. Reconstruct (s_y, s_hat, rho) from the stored statistics")
    print("=" * 76)
    for ax in ("x", "y"):
        s = float(stats["baseline_std"][ax])
        rmse = float(stats["val_rmse_float"][ax])
        r2 = max(0.0, 1.0 - (rmse / s) ** 2)
        rho = float(np.sqrt(r2))
        s_hat = rho * s
        axes[ax] = (s, s_hat, rho, rmse)
        print(
            f"{ax}: s_y={s:7.2f}  rmse={rmse:7.2f}  R2={r2:.4f}  rho={rho:.4f}  "
            f"s_hat={s_hat:6.2f}  |  mse check {rmse**2:8.1f} vs {(1 - r2) * s**2:8.1f}"
        )

    print()
    print("   s_hat << s_y: the alpha=1000 ridge is heavily shrunk, so the decoder's")
    print("   own output range is about 43% (x) / 38% (y) of the true range.")

    print()
    print("=" * 76)
    print("2. Analytic sign-flip rate at threshold 0:  arccos(rho) / pi")
    print("=" * 76)
    for ax, (s, s_hat, rho, rmse) in axes.items():
        print(f"{ax}: rho={rho:.4f} -> {np.arccos(rho) / np.pi * 100:5.1f}%  (chance = 50%)")

    print()
    print("   What rho would a 10% / 5% flip budget require?")
    for target in (0.10, 0.05):
        need_rho = float(np.cos(np.pi * target))
        print(f"     flip <= {target:.0%}  ->  rho >= {need_rho:.4f}  ->  R2 >= {need_rho**2:.4f}")

    print()
    print("=" * 76)
    print("3. Sign flip vs decision threshold (tail decisions are safer)")
    print("=" * 76)
    print(f"{'theta':>8} {'x flip%':>9} {'y flip%':>9}")
    for theta in (0, 25, 50, 100, 150, 200):
        row = []
        for ax, (s, s_hat, rho, rmse) in axes.items():
            cov = np.array([[s * s, rho * s * s_hat], [rho * s * s_hat, s_hat * s_hat]])
            v, vh = RNG.multivariate_normal([0.0, 0.0], cov, size=N // 2).T
            row.append(float(np.mean(np.sign(v - theta) != np.sign(vh - theta)) * 100))
        print(f"{theta:>8} {row[0]:>9.1f} {row[1]:>9.1f}")

    print()
    print("=" * 76)
    print("4. k-bit decision: uniform quantizer, range +/- 3*s_y, floor bins")
    print("=" * 76)
    print(f"{'k':>3} {'x exact%':>9} {'x bit-err%':>11} {'y exact%':>9} {'y bit-err%':>11}")
    for k in (1, 2, 3, 4, 5, 6):
        out = []
        for ax, (s, s_hat, rho, rmse) in axes.items():
            cov = np.array([[s * s, rho * s * s_hat], [rho * s * s_hat, s_hat * s_hat]])
            v, vh = RNG.multivariate_normal([0.0, 0.0], cov, size=N // 2).T
            span = 3 * s
            levels = 2**k
            step = 2 * span / levels
            qv = np.clip(np.floor((v + span) / step), 0, levels - 1).astype(np.int64)
            qh = np.clip(np.floor((vh + span) / step), 0, levels - 1).astype(np.int64)
            exact = float(np.mean(qv == qh) * 100)
            shifts = np.arange(k)
            bits_v = ((qv[:, None] >> shifts) & 1).astype(np.int8)
            bits_h = ((qh[:, None] >> shifts) & 1).astype(np.int8)
            bit_err = float(np.mean(bits_v != bits_h) * 100)
            out.append((exact, bit_err))
        print(f"{k:>3} {out[0][0]:>9.1f} {out[0][1]:>11.1f} {out[1][0]:>9.1f} {out[1][1]:>11.1f}")

    print()
    print("=" * 76)
    print("5. Danger zone: fraction of bins with |v| below the decoder RMSE")
    print("=" * 76)
    for ax, (s, s_hat, rho, rmse) in axes.items():
        from math import erf, sqrt

        print(f"{ax}: P(|v| < {rmse:.1f}) = {erf(rmse / (s * sqrt(2))) * 100:5.1f}%")

    print()
    print("=" * 76)
    print("6. Averaging: varies by what the decision is about")
    print("=" * 76)
    print("   (a) time-VARYING variable (trajectory control) -- rho is unchanged, so")
    print("       averaging does not help.")
    print(f"{'N bins':>7} {'x flip%':>9} {'y flip%':>9}")
    for nb in (1, 5, 10, 20):
        row = []
        for ax, (s, s_hat, rho, rmse) in axes.items():
            cov = np.array([[s * s, rho * s * s_hat], [rho * s * s_hat, s_hat * s_hat]])
            draws = RNG.multivariate_normal([0.0, 0.0], cov, size=(N // nb // 2, nb))
            row.append(float(np.mean(np.sign(draws[:, :, 0].mean(1)) != np.sign(draws[:, :, 1].mean(1))) * 100))
        print(f"{nb:>7} {row[0]:>9.1f} {row[1]:>9.1f}")

    print()
    print("   (b) time-CONSTANT variable (held intention) -- noise averages down.")
    from math import erfc, sqrt

    print(f"{'N bins':>7} {'x @|v|=50':>11} {'x @|v|=100':>11} {'y @|v|=50':>11} {'y @|v|=100':>11}")
    for nb in (1, 5, 10, 20):
        cells = []
        for ax, (s, s_hat, rho, rmse) in axes.items():
            sigma_eff = rmse / np.sqrt(nb)
            for mag in (50.0, 100.0):
                # P(sign flips) = 2 * (1 - Phi(|v|/sigma)) = erfc(|v| / (sigma * sqrt(2)))
                cells.append(float(erfc(mag / (sigma_eff * sqrt(2))) * 100))
        print(f"{nb:>7} {cells[0]:>11.1f} {cells[1]:>11.1f} {cells[2]:>11.1f} {cells[3]:>11.1f}")


if __name__ == "__main__":
    sys.exit(main())
