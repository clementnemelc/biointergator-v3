"""Task predictability vs expansion-layer wiring (mushroom-body positive control), shared pieces.

Data: Hallem & Carlson 2006 (24 ORs x 110 odours, spontaneous rates subtracted), taken from
DoOR.data (ropensci, commit db323a4) by `python olf.py build`. Every rng is seeded from
[seed, purpose, ...] so each stage can be rerun alone.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
DOOR = ROOT / "data" / "raw" / "door_db323a4"
DATA = ROOT / "data" / "raw" / "hallem2006_door.csv"
RESULTS = Path(__file__).resolve().parent / "results"

T_WIN, N_TRIALS = 0.5, 40
TR, GR, TE = range(0, 20), range(20, 30), range(30, 40)  # readout-train / growth-scoring / test trials
M, FANIN, TOPK = 2000, 6, 100
N_TASKS = 50  # tasks 0-24 are half A, 25-49 half B
TYPES = ("T1", "T2", "T3")
RNG = {"trials": 0, "split": 1, "task": 2, "wiring": 3, "wiring_alt": 4, "readout": 5, "grow": 6, "wiring_g3": 7}


def k_of(m):
    """Active cells per sample: 5 % of m, at least 1 (README §3.6); k_of(2000) == TOPK."""
    return max(1, int(0.05 * m + 0.5))


def top_k(A, k):
    """Binary mask of the k largest entries of each row."""
    out = np.zeros_like(A)
    np.put_along_axis(out, np.argpartition(-A, k - 1, axis=1)[:, :k], 1.0, axis=1)
    return out


def rng(seed, purpose, *more):
    return np.random.default_rng([seed, RNG[purpose], *more])


# ---------------------------------------------------------------- data
def build():
    """Pull the Hallem.2006.EN column out of the per-receptor DoOR files into one CSV."""
    import pandas as pd
    cols = {}
    for f in sorted(DOOR.glob("*.csv")):
        if f.name.startswith(("door", "odor", "ORs")):
            continue
        d = pd.read_csv(f, sep=";")
        if "Hallem.2006.EN" in d and d["Hallem.2006.EN"].notna().sum() > 2:
            cols[f.stem] = d.set_index("InChIKey")["Hallem.2006.EN"]
    R = pd.DataFrame(cols)
    R = R[R.notna().any(axis=1)]
    meta = pd.read_csv(DOOR / "Or22a.csv", sep=";").set_index("InChIKey")[["Name", "Class"]]
    out = meta.loc[R.index].join(R)
    out.loc["SFR", ["Name", "Class"]] = ["spontaneous firing rate", ""]
    out = pd.concat([out.loc[["SFR"]], out.drop("SFR")])
    out.to_csv(DATA, lineterminator="\n")
    print("written", DATA, out.shape)


def load():
    """-> R (110 x 24 change from spontaneous, spikes/s), sfr (24,), names, classes, receptors."""
    import pandas as pd
    d = pd.read_csv(DATA, index_col=0, keep_default_na=False, na_values=[""])
    rec = [c for c in d.columns if c not in ("Name", "Class")]
    sfr = d.loc["SFR", rec].to_numpy(float)
    d = d.drop("SFR")
    R = d[rec].to_numpy(float)
    assert R.shape == (110, 24) and not np.isnan(R).any() and not np.isnan(sfr).any()
    return R, sfr, d["Name"].to_numpy(), d["Class"].to_numpy(), rec


def trials(R, sfr, seed):
    """(110, 40, 24) single-trial rates: Poisson(lambda T) / T, lambda = max(0, sfr + response)."""
    lam = np.maximum(0.0, sfr + R)[:, None, :] * T_WIN
    return rng(seed, "trials").poisson(np.broadcast_to(lam, (len(R), N_TRIALS, R.shape[1]))) / T_WIN


def odour_split(seed, n=110):
    """New-odour split: 60 % train, 20 % growth scoring, 20 % test (66 / 22 / 22)."""
    p = rng(seed, "split").permutation(n)
    return p[:66], p[66:88], p[88:]


# ---------------------------------------------------------------- tasks
def tasks(kind, seed, R, classes):
    """(50, 110) bool odour labels for one task type."""
    Z = (R - R.mean(0)) / R.std(0)
    cls = np.unique(classes)
    Y = np.zeros((N_TASKS, len(R)), bool)
    for j in range(N_TASKS):
        g = np.random.default_rng([seed, RNG["task"], TYPES.index(kind), j])
        if kind == "T1":  # random hyperplane through the median, so classes are ~50/50
            s = Z @ g.standard_normal(Z.shape[1])
            Y[j] = s > np.median(s)
        elif kind == "T2":  # random set of chemical classes, 30-70 % of odours positive
            while True:
                y = np.isin(classes, cls[g.random(len(cls)) < 0.5])
                if 0.3 <= y.mean() <= 0.7:
                    break
            Y[j] = y
        else:  # T3: each odour rewarded or punished independently
            Y[j] = g.random(len(R)) < 0.5
    return Y


# ---------------------------------------------------------------- layers
def random_wiring(seed, purpose="wiring", m=M, n_in=24, p=None):
    """(m, n_in) 0/1, each cell picks FANIN distinct inputs (uniform, or with probabilities p)."""
    g = rng(seed, purpose)
    W = np.zeros((m, n_in))
    for i in range(m):
        W[i, g.choice(n_in, FANIN, replace=False, p=p)] = 1.0
    return W


# Receptor -> glomerulus (DoOR door_mappings.csv) and the core over-convergent community
# (Zheng et al. 2022, Fig. 3B, dark-green box). README §3.5.
GLOM = {"Or10a": "DL1", "Or19a": "DC1", "Or22a": "DM2", "Or23a": "DA3", "Or2a": "DA4m", "Or33b": "DM5 DM3",
        "Or35a": "VC3l VC3m", "Or43a": "DA4l", "Or43b": "VM2", "Or47a": "DM3", "Or47b": "VA1v", "Or49b": "VA5",
        "Or59b": "DM4", "Or65a": "DL3", "Or67a": "DM6", "Or67c": "VC4", "Or7a": "DL5", "Or82a": "VA6",
        "Or85a": "DM5", "Or85b": "VM5d", "Or85f": "DL4", "Or88a": "VA1d", "Or98a": "VM5v", "Or9a": "VM3"}
CORE = {"DM2", "DP1m", "VM2", "DL2v", "DM3", "DM4", "DM1", "VM3", "VA2", "VA4"}
BOOST = 1.35  # Fig. 3C: 1,916 observed claws from core PNs vs 1,421.7 under the random bouton model


def core_mask(receptors):
    return np.array([bool(set(GLOM[r].split()) & CORE) for r in receptors])


def g3_probs(receptors, n=20000):
    """Sampling probabilities: core receptors share weight w, the rest 1, with w set (bisection
    on n simulated cells) so core receptors get BOOST x their uniform share of all synapses."""
    core = core_mask(receptors)
    target = BOOST * core.mean()

    def share(w):
        p = np.where(core, w, 1.0) / np.where(core, w, 1.0).sum()
        g = np.random.default_rng(0)
        return np.mean([core[g.choice(len(core), FANIN, replace=False, p=p)].mean() for _ in range(n)])

    lo, hi = 1.0, 5.0
    for _ in range(30):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if share(mid) < target else (lo, mid)
    w = (lo + hi) / 2
    return np.where(core, w, 1.0) / np.where(core, w, 1.0).sum(), w


class Expansion:
    """Inputs z-scored on the training samples, cells z-scored on the training samples,
    then the k_of(m) most active cells of each sample fire (binary)."""

    def __init__(self, W, Xtrain):
        self.W, self.k = W, k_of(len(W))
        self.mu, self.sd = Xtrain.mean(0), np.maximum(Xtrain.std(0), 1e-8)
        A = self._act(Xtrain)
        self.cmu, self.csd = A.mean(0), np.maximum(A.std(0), 1e-8)

    def _act(self, X):
        return ((X - self.mu) / self.sd) @ self.W.T

    def __call__(self, X):
        return top_k((self._act(X) - self.cmu) / self.csd, self.k)


class Identity:
    """G0: receptors z-scored on the training samples, no expansion."""

    def __init__(self, Xtrain):
        self.mu, self.sd = Xtrain.mean(0), np.maximum(Xtrain.std(0), 1e-8)

    def __call__(self, X):
        return (X - self.mu) / self.sd


def delta_rule(F, Y, eta, epochs, g):
    """Normalised LMS: w += eta * (y - w.f) * f / |f|^2, targets +-1, bias input 1.
    F (n, d), Y (n, tasks) bool -> weights (d + 1, tasks). All tasks share one sample order."""
    F = np.hstack([F, np.ones((len(F), 1))])
    T = np.where(Y, 1.0, -1.0)
    Wt = np.zeros((F.shape[1], T.shape[1]))
    scale = eta / (F * F).sum(1)
    for _ in range(epochs):
        for i in g.permutation(len(F)):
            Wt += scale[i] * np.outer(F[i], T[i] - F[i] @ Wt)
    return Wt


def predict(Wt, F):
    return np.hstack([F, np.ones((len(F), 1))]) @ Wt > 0


def balanced_accuracy(P, Y):
    """Per task (column): mean of hit rate and correct-rejection rate."""
    pos, neg = Y.sum(0), (~Y).sum(0)
    return 0.5 * ((P & Y).sum(0) / np.maximum(pos, 1) + (~P & ~Y).sum(0) / np.maximum(neg, 1))


def samples(Xtr, odours, trial_idx):
    """Flatten (odour, trial) -> rows, and the odour index of each row."""
    o = np.repeat(odours, len(trial_idx))
    t = np.tile(np.asarray(trial_idx), len(odours))
    return Xtr[o, t], o


def fit_eval(make_layer, Xtr, Y, train_odours, n_train, test_odours, test_trials, eta, epochs, g):
    """Train one readout per task on n_train trials/odour of train_odours, return balanced
    accuracy (tasks,) on test_trials of test_odours. make_layer(Xtrain_rows) -> layer."""
    Xa, oa = samples(Xtr, train_odours, list(TR)[:n_train])
    Xb, ob = samples(Xtr, test_odours, test_trials)
    layer = make_layer(Xa)
    Wt = delta_rule(layer(Xa), Y[:, oa].T, eta, epochs, g)
    return balanced_accuracy(predict(Wt, layer(Xb)), Y[:, ob].T)


def self_check():
    g = np.random.default_rng(0)
    W = random_wiring(0, m=50)
    assert (W.sum(1) == FANIN).all() and k_of(M) == TOPK and k_of(1) == 1
    X = g.standard_normal((200, 24))
    E = Expansion(random_wiring(0), X)
    assert (E(X).sum(1) == TOPK).all()
    # delta rule approaches the least-squares readout it is the online version of
    Y = (X @ g.standard_normal(24) > 0)[:, None]
    Xb = np.hstack([X, np.ones((200, 1))])
    ols = balanced_accuracy(Xb @ np.linalg.lstsq(Xb, np.where(Y, 1.0, -1.0), rcond=None)[0] > 0, Y)[0]
    assert balanced_accuracy(predict(delta_rule(X, Y, 0.1, 20, g), X), Y)[0] > ols - 0.03
    P, Yb = np.array([[1], [0], [0], [0]], bool), np.array([[1], [1], [0], [0]], bool)
    assert balanced_accuracy(P, Yb)[0] == 0.75
    if DATA.exists():
        R, sfr, _, classes, rec = load()
        assert set(rec) == set(GLOM) and core_mask(rec).sum() == 6
        Xt = trials(R, sfr, 0)
        assert Xt.shape == (110, 40, 24) and (Xt >= 0).all()
        assert np.allclose(Xt.mean(1), np.maximum(0, sfr + R), atol=6 * np.sqrt(np.maximum(sfr + R, 1) / (T_WIN * 40)).max())
        for k in TYPES:
            Yk = tasks(k, 0, R, classes)
            assert Yk.shape == (50, 110) and Yk.any(1).all() and (~Yk).any(1).all()
        T2 = tasks("T2", 0, R, classes).mean(1)
        assert ((T2 >= 0.3) & (T2 <= 0.7)).all()
    print("olf self-check ok")


if __name__ == "__main__":
    build() if sys.argv[1:] == ["build"] else self_check()
