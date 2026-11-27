---
type: 索引
purpose: data/ 裡有哪些資料、從哪裡來、是不是完整未被改動？
summary: |
  三個資料檔：NLB MC_Maze 的 small 訓練集（29,207,528 位元組，SHA-256 為 dcaf3a524e2b… 開頭）、FlyHash 先導用的 MNIST（54,950,490 位元組，SHA-256 為 82d7d7da0b83… 開頭），以及嗅覺實驗用的 Hallem & Carlson 2006 受體反應（18,685 位元組，SHA-256 為 1945f1d119e6… 開頭，取自 DoOR.data）。
  它們放在 data/raw/ 且被 git 忽略，所以靠底下記錄的雜湊與大小確認沒有被動過。
status: active
date: 2026-11-28
produced_by: []
cites: ["[[V3_V2_INVENTORY]]"]
---

# data/ 目錄說明

## 1. 檔案

| 檔名 | 大小 | SHA-256 |
|---|---|---|
| `data/raw/mc_maze_small_train.nwb` | 29,207,528 位元組（29.2 MB） | `dcaf3a524e2b2f65f163ee3b07789b8474bdfc6ca66098bc542ab93dff489884` |
| `data/raw/mnist_784.npz` | 54,950,490 位元組（55.0 MB） | `82d7d7da0b83f77dcc7ac11ae0802ab24a6f521ae149f3d623c74ab37f2228b5` |
| `data/raw/hallem2006_door.csv` | 18,685 位元組 | `1945f1d119e6182993476c7eece35d2434c5c0d28cbae0cec0e228d6d27b4403` |

## 2. 來源

- **資料集**：Neural Latents Benchmark（NLB）— MC_Maze，**small** 版本、**訓練**切分。
- **取得方式**：從 v2 的工作目錄複製而來（`v2_import/experiments/nlb_regression/data/mc_maze_small_train.nwb`），複製後以 SHA-256 逐一比對確認一致。
- **內容規模**：142 個神經單元、100 次試驗、10 ms 分箱。這是唯一在本地的 NLB 資料；完整的 NLB 資料集**還沒下載**，也還沒驗證格式（見 `docs/V3_V2_INVENTORY.md` 第 7 節）。

### MNIST（`mnist_784.npz`）

- **資料集**：OpenML `mnist_784`，version 1（70,000 × 784，像素 0–255，未縮放）。
- **取得方式**：`sklearn.datasets.fetch_openml("mnist_784", version=1, as_frame=False, parser="liac-arff")`（scikit-learn 1.9.1），轉成 `uint8` 後以 `np.savez` 存成 `X`（70,000 × 784）與 `y`（標籤）。SHA-256 是這個 `.npz` 檔的雜湊。
- **用途**：FlyHash 先導實驗（`experiments/flyhash/`），取前 10,000 筆。

### Hallem & Carlson 2006（`hallem2006_door.csv`）

- **資料集**：Hallem & Carlson 2006 的 24 個嗅覺受體 × 110 種氣味反應（spikes/s，已減去自發發火率），加一列各受體的自發發火率。DoOR 的資料集說明標註「SFR reported: yes、SFR subtracted: yes」。
- **取得方式**：2026-11-28 從 GitHub `ropensci/DoOR.data` 的 `data/` 下載全部 89 個 `.csv`，固定在 commit `db323a496577c4b4a72b5c2fcd1859e07521ffb5`，放在 `data/raw/door_db323a4/`（5.7 MB）。再由 `experiments/olfaction/olf.py build` 抽出各受體檔的 `Hallem.2006.EN` 欄，加上 `Or22a.csv` 的氣味名稱與化學類別（`Class`），存成這個檔。
- **用途**：嗅覺實驗（`experiments/olfaction/`）。

## 3. 為什麼不在 git 裡

`data/raw/` 被 `.gitignore` 忽略：二進位大檔不進版本控制。要確認手上的檔案是同一份，請比對上面的**大小與 SHA-256**，不要靠檔名。

驗證指令（PowerShell）：

```
Get-FileHash data/raw/mc_maze_small_train.nwb -Algorithm SHA256
```

## 4. 使用前必讀的資料層警告

v2 的 `nlb_regression` 預檢（`experiments/nlb_regression/preflight/NLB_REGRESSION_PREFLIGHT_FINDINGS.md` 在 v2）發現，直接照預設做二值化會讓 RMSE 等於「預測平均值」：

- 4 個分位數門檻塌成 0.0，98.8% 的 bin 是 0 次放電；
- 合法碼空間 625 個，實際只出現 11–12 種 pattern；
- Variant B 有 42.4% 的 label 衝突。

v3 的二值化流程必須先處理這件事。
