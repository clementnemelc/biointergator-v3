"""Deep-learning reference point for single-trial orientation decoding (spec and frozen criteria: MINIMAL_EXPERIMENT.md).

Three gradient-trained float arms on the same animals, k=128, time split, z-scored float input, 16-channel softmax + drive readout:
MLP, CNN-sorted (neurons ordered by training-set preferred orientation), CNN-random (subset order as drawn).
Reuses threshold_limit.py without modifying it.

    python -I experiments/cnn_decoder/cnn_decoder.py --data-dir <stringer_single_trial> [--selfcheck] [--device cuda]
"""
import argparse
import csv
import hashlib
import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "threshold_limit"))
import threshold_limit as tl  # noqa: E402  (pins single-thread BLAS before numpy loads)

import numpy as np  # noqa: E402

ca, sc = tl.ca, tl.sc
TL = HERE.parent / "threshold_limit"
TAGS, PRIMARY, K, N = tl.TAGS, tl.PRIMARY, tl.K, tl.N
SEEDS = range(5)
ARMS = ("MLP", "CNN-sorted", "CNN-random")
WIDTHS = {"MLP": (64, 256), "CNN-sorted": (8, 16), "CNN-random": (8, 16)}
HPS = {arm: tuple((lr, wd, label, w) for lr in (0.001, 0.003) for wd in (1e-4, 1e-2) for label in ("hard", "vm") for w in WIDTHS[arm]) for arm in ARMS}
MARGIN, BOUND = 1.0, 0.5
CONTRASTS = (("N1", "MLP", "R", "非劣（邊界 +1°）"), ("N2", "CNN-sorted", "R", "非劣（邊界 +1°）"), ("E1", "CNN-sorted", "CNN-random", "效應（對 0）"), ("E2", "CNN-sorted", "MLP", "效應（對 0）"))
QUOTED = {"C1": 18.94, "C3": 17.78, "Rb": 12.42, "R": 10.78, "T-G": 10.26, "F3": 10.00, "stage4_float_hidden": "9.99–10.12"}  # quoted from the spec, not re-run
ANCHOR_METHODS = ("R", "Rb", "C1", "C3")
short = lambda tag: tag.split("_")[0]


# ------------------------------------------------------------------ data
def tuning_order(z_fit, angle_fit):
    """Column order by preferred orientation psi (C1's definition on z clipped at 0); fit rows only."""
    x = np.maximum(z_fit, 0.0)
    a = np.deg2rad(2 * angle_fit)
    psi = np.mod(np.rad2deg(np.arctan2(x.T @ np.sin(a), x.T @ np.cos(a))) / 2, 180)
    silent = x.sum(0) == 0
    psi[silent] = 0.0
    return np.argsort(psi, kind="stable"), int(silent.sum())


def inputs(tag, seed, arm, validate, perm=None, shuffle_test=False):
    """z-scored input for every row. Scaler and ordering use rows [:n_fit] only (80% of the training half when validate, else all of it)."""
    data, angle = ca.session_subset(tag, seed, K)
    n_train = len(angle) // 2
    n_fit = int(n_train * 0.8) if validate else n_train
    if shuffle_test:  # selfcheck 4: rows outside the training half must not change anything fitted
        data = np.concatenate([data[:n_train], data[n_train:][np.random.default_rng(0).permutation(len(angle) - n_train)]])
    mu, sd = sc.fit_scaler(data[:n_fit])
    z = (data - mu) / sd
    order, silent = np.arange(K), 0
    if perm is not None:
        order = np.asarray(perm)
    if arm == "CNN-sorted":
        order, silent = tuning_order(z[:n_fit], angle[:n_fit])
    return z[:, order], angle, n_train, n_fit, order, silent


# ------------------------------------------------------------------ nets (main process only)
def build_net(torch, arm, width):
    nn = torch.nn
    if arm == "MLP":
        return nn.Sequential(nn.Linear(K, width), nn.ReLU(), nn.Linear(width, N))
    conv = lambda i: nn.Conv1d(i, width, 5, padding=2, padding_mode="circular")
    return nn.Sequential(nn.Unflatten(1, (1, K)), conv(1), nn.ReLU(), conv(width), nn.ReLU(), nn.Flatten(), nn.Linear(width * K, N))


def macs(arm, width):
    """Multiply-adds per trial (proxy; float network, not comparable with +-1 synapses)."""
    return K * width + width * N if arm == "MLP" else K * 5 * width + K * 5 * width * width + K * width * N


def train_net(arm, hp, x_fit, a_fit, x_val=None, a_val=None, seed=0, epochs=None):
    """Adam + softmax cross-entropy, batching / patience / CPU-side randomness as tl.train_torch.

    Returns (predict, best_epoch, best_val_mae, loss curve, net). predict uses the weights at the last epoch run,
    so it is only meaningful for a refit with a fixed `epochs`.
    """
    lr, wd, label, width = hp
    torch = tl.torch_module()
    torch.backends.cudnn.deterministic = True
    torch.manual_seed(seed)
    device = tl.torch_device(torch)
    net = build_net(torch, arm, width).to(device)  # initialised on the CPU, so the start does not depend on the device
    x = torch.from_numpy(np.asarray(x_fit, dtype=np.float32)).to(device)
    target = torch.from_numpy(tl.soft_targets(a_fit, label).astype(np.float32)).to(device)
    weights, biases = [p for p in net.parameters() if p.dim() > 1], [p for p in net.parameters() if p.dim() == 1]
    optimizer = torch.optim.Adam([{"params": weights, "weight_decay": wd}, {"params": biases, "weight_decay": 0.0}], lr=lr)

    def predict(rows):
        with torch.no_grad():
            logits = net(torch.from_numpy(np.asarray(rows, dtype=np.float32)).to(device))
        assert logits.shape == (len(rows), N)
        return tl.decode_posterior(logits.cpu().numpy().astype(float))

    generator = torch.Generator().manual_seed(seed)
    best, curve = (np.inf, 0), []
    for epoch in range(1, (epochs if epochs is not None else tl.MAX_EPOCHS) + 1):
        total = torch.zeros((), device=device)
        for batch in torch.randperm(len(x), generator=generator).to(device).split(tl.BATCH):
            optimizer.zero_grad()
            loss = -(target[batch] * torch.log_softmax(net(x[batch]), 1)).sum(1).mean()
            loss.backward()
            optimizer.step()
            total += loss.detach() * len(batch)
        curve.append(float(total) / len(x))
        if x_val is not None:
            error = float(sc.circular_error(a_val, predict(x_val)).mean())
            if error < best[0]:
                best = (error, epoch)
            if epoch - best[1] >= tl.PATIENCE:
                break
    if x_val is None:
        best = (None, epochs)
    return predict, best[1], best[0], curve, net


def validate_one(tag, seed, arm, hp, perm=None):
    x, angle, n_train, n_fit, _, _ = inputs(tag, seed, arm, True, perm)
    _, epoch, val, _, _ = train_net(arm, hp, x[:n_fit], angle[:n_fit], x[n_fit:n_train], angle[n_fit:n_train], seed)
    return val, epoch


def fit_test(tag, seed, arm, hp, epoch, perm=None):
    """Refit on the whole training half for `epoch` epochs; one test evaluation."""
    x, angle, n_train, _, _, silent = inputs(tag, seed, arm, False, perm)
    predict, _, _, _, net = train_net(arm, hp, x[:n_train], angle[:n_train], seed=seed, epochs=epoch)
    pred = predict(x[n_train:])
    assert pred.min() >= 0 and pred.max() < 180
    return {"test_mae_deg": float(sc.circular_error(angle[n_train:], pred).mean()), "train_mae_deg": float(sc.circular_error(angle[:n_train], predict(x[:n_train])).mean()),
            "epochs": epoch, "params": sum(p.numel() for p in net.parameters()), "silent_neurons": silent}


def select_tag(tag):
    """Validation MAE and best epoch for every arm x hp x seed of one animal; cached so an interrupted run resumes."""
    cache = HERE / "_cache" / f"{tag}.json"
    if cache.exists():
        return json.loads(cache.read_text(encoding="utf-8"))
    start = time.time()
    scores = {arm: {str(hp): {str(seed): validate_one(tag, seed, arm, hp) for seed in SEEDS} for hp in HPS[arm]} for arm in ARMS}
    cache.parent.mkdir(exist_ok=True)
    cache.write_text(json.dumps(scores), encoding="utf-8")
    print(f"selection {tag}: {(time.time() - start) / 60:.1f} min", flush=True)
    return scores


def pick(scores, arm, tags):
    """hp with the lowest validation MAE, averaged over seeds within each animal and then over `tags`; ties -> smaller str(hp)."""
    return min(HPS[arm], key=lambda hp: (float(np.mean([np.mean([scores[t][arm][str(hp)][str(s)][0] for s in SEEDS]) for t in tags])), str(hp)))


# ------------------------------------------------------------------ anchors, statistics
def stage1():
    with (TL / "result_stage1.csv").open(encoding="utf-8") as handle:
        return [r for r in csv.DictReader(handle) if r["method"] in ANCHOR_METHODS]


def anchor_table(rows, seeds=tl.SEEDS):
    return {m: {t: float(np.mean([float(r["test_mae_deg"]) for r in rows if (r["tag"], r["method"]) == (t, m) and int(r["seed"]) in seeds])) for t in TAGS} for m in ANCHOR_METHODS}


def verdict(cid, test, p_holm):
    if cid.startswith("N"):
        return "非劣" if p_holm < 0.05 and test["ci_high"] <= MARGIN else ("較差" if p_holm < 0.05 and test["ci_low"] > MARGIN else "未定")
    if p_holm < 0.05 and (test["ci_low"] > 0 or test["ci_high"] < 0) and abs(test["mean"]) >= BOUND:
        return "有效應"
    return "無實質差異" if -BOUND <= test["ci_low"] and test["ci_high"] <= BOUND else "未定"


def contrasts_for(series):
    deltas = [series[a] - series[b] for _, a, b, _ in CONTRASTS]
    tests = [ca.margin_test(d, MARGIN if cid.startswith("N") else 0.0) for (cid, *_), d in zip(CONTRASTS, deltas)]
    adjusted = ca.holm([t["p"] for t in tests])
    return [{"id": cid, "contrast": f"{a} − {b}", "type": kind, **t, "p_holm": p, "verdict": verdict(cid, t, p), "by_animal": dict(zip(PRIMARY, d.tolist()))}
            for (cid, a, b, kind), t, p, d in zip(CONTRASTS, tests, adjusted, deltas)]


def interpret(contrasts, cells):
    """Only the conclusions the spec's section 6 table allows."""
    c = {x["id"]: x for x in contrasts}
    n = (c["N1"]["verdict"], c["N2"]["verdict"])
    out = []
    if n == ("非劣", "非劣"):
        out.append("N1、N2 都非劣：在這份資料上，深度模型與線性解碼分不出高下；建構式的落後不是「沒用深度學習」造成的。")
    elif "較差" in n:
        out.append("N1 或 N2 較差：這個規模（約 2,300 個訓練試次）下，深度模型過擬合。訓練 MAE：" + "、".join(f"{a} {cells[a]['train_mean']:.2f}°" for a in ARMS) + "。")
    if "未定" in n:
        out.append("、".join(f"{k} {c[k]['verdict']}" for k in ("N1", "N2")) + "：未定的那個比較不能下「非劣」或「較差」的結論；「怎麼讀」表格沒有對應的結論可寫。")
    e1 = c["E1"]
    if e1["verdict"] == "有效應" and e1["mean"] < 0:
        out.append("E1 有效應（sorted 較準）：依調諧排序給了卷積可用的結構。排序用了方向調諧這個領域先驗，所以 CNN-sorted 不是「通用的 CNN」。")
    elif e1["verdict"] == "有效應":
        out.append("E1 有效應但方向相反（sorted 較差）：事前的「怎麼讀」表格沒有這一列，只照實報告。")
    else:
        out.append(f"E1 {e1['verdict']}：沒有證據顯示卷積用到了結構；CNN 在這個輸入上等同一個參數較多的全連接模型。")
    out.append(f"E2（CNN-sorted − MLP）{c['E2']['verdict']}。")
    for k in ("N1", "N2"):
        if c[k]["ci_high"] < 0:
            out.append(f"事後觀察（不是事前判定）：{k} 的 95% CI 上界 {c[k]['ci_high']:+.2f}° < 0。")
    return out


# ------------------------------------------------------------------ report
def write_summary(p):
    cells, rows = p["cells"], p["per_seed"]
    lines = ["# 深度學習對照（MLP、1D-CNN）：結果", "", f"規格：`MINIMAL_EXPERIMENT.md`（SHA256 `{p['spec_sha256']}`）。裝置：{p['device']}。耗時 {p['minutes']:.1f} 分鐘。" + (f" 偏離：{p['deviation']}" if p["deviation"] else ""), "", "## 自檢", ""]
    lines += [f"{i}. {'通過' if item['pass'] else '未通過'}：{item['text']}" for i, item in enumerate(p["selfcheck"]["items"], 1)]
    lines += ["", "## 結果（5 隻動物平均 ± SD，度；同 session 選參）", "", "| arm | 測試 MAE | 訓練 MAE | 驗證 MAE | 參數數 | 最佳 epoch |", "|---|---:|---:|---:|---:|---:|"]
    lines += [f"| {a} | {c['mean']:.2f} ± {c['sd_animals']:.2f} | {c['train_mean']:.2f} | {c['val_mean']:.2f} | {c['params']} | {c['epochs']} |" for a, c in cells.items()]
    lines += ["", f"R（第 1 階段，10 個 seed）5 隻動物平均 {p['anchors']['R_mean_10_seeds']:.2f}°。", "", "## 事前判定（Holm 4 個）", "", "| 比較 | 類型 | Δ [95% CI] | p | Holm p | 判定 |", "|---|---|---:|---:|---:|---|"]
    lines += [f"| **{c['id']}** {c['contrast']} | {c['type']} | {c['mean']:+.2f} [{c['ci_low']:+.2f}, {c['ci_high']:+.2f}] | {c['p']:.4f} | {c['p_holm']:.4f} | **{c['verdict']}** |" for c in p["contrasts"]]
    lines += ["", "N1、N2 的 p 是對邊界 +1° 的檢定；E1、E2 是對 0。R 依規格取第 1 階段的逐動物結果（seed 0–9 平均）；三個 arm 是 seed 0–4。", "", "每隻動物的 Δ：", "", "| 比較 | " + " | ".join(map(short, PRIMARY)) + " |", "|---|" + "---:|" * len(PRIMARY)]
    lines += [f"| {c['id']} | " + " | ".join(f"{c['by_animal'][t]:+.2f}" for t in PRIMARY) + " |" for c in p["contrasts"]]
    lines += ["", "敏感度（描述，不是事前判定）：R 改用與三個 arm 相同的 seed 0–4 時，" + "；".join(f"{c['id']} {c['mean']:+.2f} [{c['ci_low']:+.2f}, {c['ci_high']:+.2f}]，Holm p {c['p_holm']:.4f}，{c['verdict']}" for c in p["contrasts_seed_matched_descriptive"] if c["id"].startswith("N")) + "。",
              "", "## 逐動物測試 MAE（* GT1 只描述）", "", "R、Rb、C1、C3 取自第 1 階段（seed 0–9 平均），沒有重跑；三個 arm 是 seed 0–4 平均。", "", "| 動物 | 選參 | R | Rb | C1 | C3 | MLP | CNN-sorted | CNN-random |", "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    mean_of = lambda tag, arm, protocol: float(np.mean([r["test_mae_deg"] for r in rows if (r["tag"], r["arm"], r["protocol"]) == (tag, arm, protocol)]))
    a = p["anchors"]["by_animal"]
    for protocol, label in (("same_session", "同 session"), ("loao", "跨動物")):
        for tag in TAGS:
            lines.append(f"| {short(tag)}{'*' if tag not in PRIMARY else ''} | {label} | " + " | ".join(f"{a[m][tag]:.2f}" for m in ANCHOR_METHODS) + " | " + " | ".join(f"{mean_of(tag, arm, protocol):.2f}" for arm in ARMS) + " |")
        lines.append(f"| **5 隻平均** | {label} | " + " | ".join(f"{np.mean([a[m][t] for t in PRIMARY]):.2f}" for m in ANCHOR_METHODS) + " | " + " | ".join(f"{np.mean([mean_of(t, arm, protocol) for t in PRIMARY]):.2f}" for arm in ARMS) + " |")
    lines += ["", "選到的超參數 (lr, wd, 標籤, 寬度)：", "", "| 動物 | 選參 | MLP | CNN-sorted | CNN-random |", "|---|---|---|---|---|"]
    lines += [f"| {short(tag)} | {label} | " + " | ".join(f"`{p['chosen'][protocol][tag][arm]}`" for arm in ARMS) + " |" for protocol, label in (("same_session", "同 session"), ("loao", "跨動物")) for tag in TAGS]
    s = p["permutation_sensitivity"]
    lines += ["", "## 描述", "", "- 跨動物選參（5 隻平均，只描述）：" + "、".join(f"{arm} {np.mean([mean_of(t, arm, 'loao') for t in PRIMARY]):.2f}°（同 session {cells[arm]['mean']:.2f}°）" for arm in ARMS) + "。",
              f"- CNN-random 對排列的敏感度（GT2、seed 0、5 個排列，沿用同 session 選到的超參數與 epoch）：測試 MAE {min(s['test_mae_deg']):.2f}–{max(s['test_mae_deg']):.2f}°（" + "、".join(f"{v:.2f}" for v in s["test_mae_deg"]) + "；第一個是原始順序）。",
              f"- 既有參照值（直接引用、沒有重跑）：C1 {QUOTED['C1']}°、C3 {QUOTED['C3']}°、Rb {QUOTED['Rb']}°、R {QUOTED['R']}°、T-G {QUOTED['T-G']}°、F3 {QUOTED['F3']:.2f}°；第 4 階段浮點隱藏層 {QUOTED['stage4_float_hidden']}°。T-G、F3 與第 4 階段用的是 1,024 條 therm8 輸入，與本實驗的 128 條浮點輸入不同。",
              f"- CNN-sorted 排序時訓練組完全沒有正值的神經元數：最多 {p['silent_neurons_max']} 個。",
              "- 成本代理量（浮點網路，不能與 ±1 突觸直接比）：", "", "| 模型 | 參數數 | 每試次乘加次數（代理） |", "|---|---:|---:|"]
    lines += [f"| {name} | {c['params']} | {c['macs']} |" for name, c in p["cost"].items()]
    lines += ["", "## 解讀", ""] + [f"- {t}" for t in p["interpretation"]]
    lines += ["", "## 限制", "", "- 只有 5 隻動物、每隻一個 session、單一實驗室、單一刺激；df=4。", "- 輸入是預先抽出的 128 個神經元的每試次反應值，不是成像影像。這不是 CNN 通常被使用的情境。",
              "- 架構只有一種 CNN（兩層、kernel 5、無 pooling）與一種 MLP（一層隱藏層），沒有搜尋；結果不能代表這兩類模型的上限。", "- 每隻動物約 2,100–2,700 個訓練試次，對深度模型偏少。",
              "- 選參協定是 80／20 驗證，R 是 5-fold CV，兩者不同（沿用既有流程）。", "- 跨動物選參只選超參數，權重與 epoch 仍在該動物內決定。", "- 只用 drive 讀出、浮點權重；與 F2／F3 的閾值網路不是同一類比較。",
              "- 規格同時寫了「seed 0–4」與「R 取第 1 階段結果（10.78°）」；10.78° 是 seed 0–9 的平均。主判定照規格字面用第 1 階段的逐動物 R，seed 對齊的版本列為敏感度描述。",
              "- 排列敏感度沿用原始順序選出的 epoch，沒有為每個排列重新選。", "- GPU 卷積不保證逐位元可重現；重跑的數字可能在小數後幾位不同。", "- 沒有畫 `fig_cnn_decoder.png`（規格標為可選）。"]
    (HERE / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


# ------------------------------------------------------------------ entry points
def selfcheck():
    items, tag, hp0 = [], PRIMARY[0], {"MLP": (0.001, 1e-4, "hard", 64), "CNN-sorted": (0.001, 1e-4, "hard", 8), "CNN-random": (0.001, 1e-4, "hard", 8)}

    def record(ok, text):
        items.append({"pass": bool(ok), "text": text})
        print(f"item {len(items)} {'OK' if ok else 'FAILED'}: {text}".encode("ascii", "replace").decode(), flush=True)

    # 1: R through this script's pipeline, stage 1's alpha, every animal and seed
    worst = 0.0
    for r in (r for r in stage1() if r["method"] == "R"):
        x, angle, n_train, *_ = inputs(r["tag"], int(r["seed"]), "MLP", False)
        w, b = ca.ridge_primal(x[:n_train], sc.double_angle(angle[:n_train]), float(r["alpha"]))
        worst = max(worst, abs(float(sc.circular_error(angle[n_train:], ca.to_angle(x[n_train:] @ w + b)).mean()) - float(r["test_mae_deg"])))
    r_mean = float(np.mean([anchor_table(stage1())["R"][t] for t in PRIMARY]))
    record(worst <= 1e-6 and round(r_mean, 2) == 10.78, f"R 重現第 1 階段（6 隻動物 x seed 0–9，最大差 {worst:.1e} ≤ 1e-6）；5 隻動物平均 {r_mean:.4f}°")

    # 2-3: shapes, angle range, parameter counts, sorted vs random differ only by a column permutation
    torch = tl.torch_module()
    xs, angle, n_train, _, order, _ = inputs(tag, 0, "CNN-sorted", False)
    xr = inputs(tag, 0, "CNN-random", False)[0]
    shapes = {}
    for arm in ARMS:
        net = build_net(torch, arm, hp0[arm][3])
        first = net[0](torch.zeros(7, K))
        shapes[arm] = (tuple(first.shape) if arm != "MLP" else (7, K), tuple(net(torch.zeros(7, K)).shape), sum(p.numel() for p in net.parameters()))
    predict = train_net("CNN-sorted", hp0["CNN-sorted"], xs[:200], angle[:200], seed=0, epochs=1)[0]
    pred = predict(xs[n_train:])
    record(shapes["MLP"][:2] == ((7, K), (7, N)) and shapes["CNN-sorted"][:2] == ((7, 1, K), (7, N)) and pred.min() >= 0 and pred.max() < 180,
           f"形狀 MLP (n, {K})、CNN (n, 1, {K})、輸出 (n, {N})；預測角度範圍 [{pred.min():.2f}, {pred.max():.2f}]")
    record(shapes["CNN-sorted"][2] == shapes["CNN-random"][2] and np.array_equal(xs, xr[:, order]) and sorted(order) == list(range(K)),
           f"CNN-sorted 與 CNN-random 參數數相同（C=8：{shapes['CNN-sorted'][2]}），輸入只差欄位排列")

    # 4: ordering from fit rows only
    same = all(np.array_equal(inputs(tag, 0, "CNN-sorted", v)[4], inputs(tag, 0, "CNN-sorted", v, shuffle_test=True)[4]) for v in (True, False))
    record(same, "打亂測試組後重算，CNN-sorted 的排序不變（選參與重訓兩種 fit rows 都驗）")

    # 5: training loss falls on 200 rows in 20 epochs
    curves = {arm: train_net(arm, hp0[arm], inputs(tag, 0, arm, False)[0][:200], angle[:200], seed=0, epochs=20)[3] for arm in ARMS}
    record(all(c[-1] < c[0] for c in curves.values()), "200 列、20 epoch 的訓練 loss：" + "、".join(f"{arm} {c[0]:.3f}→{c[-1]:.3f}" for arm, c in curves.items()))

    # 6: MLP under a fixed column permutation
    perm = np.random.default_rng(123).permutation(K)
    start = time.time()
    maes = [fit_test(tag, 0, "MLP", hp0["MLP"], validate_one(tag, 0, "MLP", hp0["MLP"], p)[1], p)["test_mae_deg"] for p in (None, perm)]
    record(abs(maes[0] - maes[1]) <= 0.5, f"MLP 欄位排列前後測試 MAE {maes[0]:.3f}° / {maes[1]:.3f}°，差 {abs(maes[0] - maes[1]):.3f}° ≤ 0.5°（{short(tag)}、seed 0、hp {hp0['MLP']}）")
    print(f"one MLP validate+refit pair: {(time.time() - start) / 2:.1f}s", flush=True)

    ok = all(i["pass"] for i in items)
    (HERE / "selfcheck.json").write_text(json.dumps({"pass": ok, "device": os.environ["TL_DEVICE"], "items": items}, indent=1, ensure_ascii=False), encoding="utf-8")
    print("selfcheck OK" if ok else "selfcheck FAILED: stop and report", flush=True)
    return ok


def run(device):
    start = time.time()
    spec_sha = hashlib.sha256((HERE / "MINIMAL_EXPERIMENT.md").read_bytes()).hexdigest()
    scores = {tag: select_tag(tag) for tag in TAGS}
    chosen = {"same_session": {t: {arm: pick(scores, arm, [t]) for arm in ARMS} for t in TAGS},
              "loao": {t: {arm: pick(scores, arm, [o for o in TAGS if o != t]) for arm in ARMS} for t in TAGS}}
    fitted, rows = {}, []
    for protocol in ("same_session", "loao"):
        for tag in TAGS:
            for arm in ARMS:
                hp = chosen[protocol][tag][arm]
                for seed in SEEDS:
                    val, epoch = scores[tag][arm][str(hp)][str(seed)]
                    if (tag, arm, hp, seed) not in fitted:  # loao reuses the same-session fit when it picks the same hp
                        fitted[tag, arm, hp, seed] = fit_test(tag, seed, arm, hp, epoch)
                    rows.append({"tag": tag, "seed": seed, "arm": arm, "protocol": protocol, **fitted[tag, arm, hp, seed], "val_mae_deg": val, "hp": list(hp)})
            print(f"{protocol} {tag} done at {(time.time() - start) / 60:.1f} min", flush=True)

    def animal(arm, field="test_mae_deg", tags=PRIMARY):
        return np.array([np.mean([r[field] for r in rows if (r["tag"], r["arm"], r["protocol"]) == (t, arm, "same_session")]) for t in tags])

    s1 = stage1()
    by_animal = anchor_table(s1)
    series = {arm: animal(arm) for arm in ARMS}
    contrasts = contrasts_for(series | {"R": np.array([by_animal["R"][t] for t in PRIMARY])})
    matched = contrasts_for(series | {"R": np.array([anchor_table(s1, SEEDS)["R"][t] for t in PRIMARY])})
    cells = {arm: {"mean": float(series[arm].mean()), "sd_animals": float(series[arm].std(ddof=1)), "train_mean": float(animal(arm, "train_mae_deg").mean()), "val_mean": float(animal(arm, "val_mae_deg").mean()),
                   "params": "–".join(map(str, sorted({r["params"] for r in rows if r["arm"] == arm and r["protocol"] == "same_session" and r["tag"] in PRIMARY}))),
                   "epochs": "–".join(map(str, (lambda e: (min(e), max(e)))([r["epochs"] for r in rows if r["arm"] == arm and r["protocol"] == "same_session" and r["tag"] in PRIMARY]))),
                   "by_animal": dict(zip(TAGS, animal(arm, tags=TAGS).tolist()))} for arm in ARMS}
    torch = tl.torch_module()
    cost = {"R（ridge，128 → 2）": {"params": 2 * K + 2, "macs": 2 * K}} | {f"{arm.split('-')[0]}（寬度 {w}）": {"params": sum(p.numel() for p in build_net(torch, arm, w).parameters()), "macs": macs(arm, w)} for arm in ARMS[:2] for w in WIDTHS[arm]}
    tag, hp = PRIMARY[0], chosen["same_session"][PRIMARY[0]]["CNN-random"]
    epoch = scores[tag]["CNN-random"][str(hp)]["0"][1]
    perms = [fitted[tag, "CNN-random", hp, 0]["test_mae_deg"]] + [fit_test(tag, 0, "CNN-random", hp, epoch, np.random.default_rng(s).permutation(K))["test_mae_deg"] for s in range(1, 5)]
    minutes = (time.time() - start) / 60
    payload = {"spec": "MINIMAL_EXPERIMENT.md", "spec_sha256": spec_sha, "device": device, "minutes": minutes, "deviation": None,
               "selfcheck": json.loads((HERE / "selfcheck.json").read_text(encoding="utf-8")),
               "anchors": {"source": "threshold_limit/result_stage1.csv (seeds 0-9), not re-run; R reproduced by --selfcheck", "by_animal": by_animal, "R_mean_10_seeds": float(np.mean([by_animal["R"][t] for t in PRIMARY])),
                           "R_mean_seeds_0_4": float(np.mean([anchor_table(s1, SEEDS)["R"][t] for t in PRIMARY])), "quoted": QUOTED},
               "cells": cells, "contrasts": contrasts, "contrasts_seed_matched_descriptive": matched, "interpretation": interpret(contrasts, cells),
               "chosen": {pr: {t: {arm: list(hp) for arm, hp in c.items()} for t, c in by.items()} for pr, by in chosen.items()},
               "permutation_sensitivity": {"tag": tag, "seed": 0, "hp": list(hp), "epochs": epoch, "test_mae_deg": perms}, "silent_neurons_max": max(r["silent_neurons"] for r in rows), "cost": cost, "per_seed": rows}
    (HERE / "result.json").write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")
    with (HERE / "result.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["tag", "seed", "arm", "protocol", "test_mae_deg", "train_mae_deg", "val_mae_deg", "epochs", "params"])
        writer.writerows([r["tag"], r["seed"], r["arm"], r["protocol"], r["test_mae_deg"], r["train_mae_deg"], r["val_mae_deg"], r["epochs"], r["params"]] for r in rows)
    write_summary(payload)
    for c in contrasts:
        print(f"{c['id']} {c['mean']:.3f} [{c['ci_low']:.3f}, {c['ci_high']:.3f}] holm {c['p_holm']:.4f} {c['verdict']}".encode("ascii", "replace").decode(), flush=True)  # the Windows console codec is gbk
    print(f"done in {minutes:.1f} min", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", required=True)
    parser.add_argument("--selfcheck", action="store_true")
    parser.add_argument("--device", default="cuda")
    args = parser.parse_args()
    os.environ["TL_DEVICE"] = args.device  # tl.torch_device reads this
    prepared = ca.prepare_stringer(args.data_dir)
    ca.init_worker5(prepared)
    tl.init_worker(prepared)
    if args.selfcheck:
        sys.exit(0 if selfcheck() else 1)
    check = HERE / "selfcheck.json"
    assert check.exists() and json.loads(check.read_text(encoding="utf-8"))["pass"], "run --selfcheck first; every item must pass"
    run(args.device)


if __name__ == "__main__":
    main()
