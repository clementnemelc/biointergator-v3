---
type: 索引
purpose: data/ 裡有哪些資料、從哪裡來、是不是完整未被改動？
summary: |
  只有一個資料檔：NLB MC_Maze 的 small 訓練集，29,207,528 位元組，SHA-256 為 dcaf3a524e2b… 開頭。
  它放在 data/raw/ 且被 git 忽略，所以靠底下記錄的雜湊與大小確認沒有被動過。
status: active
date: 2026-11-21
produced_by: []
cites: ["[[V3_V2_INVENTORY]]"]
---

# data/ 目錄說明

## 1. 檔案

| 檔名 | 大小 | SHA-256 |
|---|---|---|
| `data/raw/mc_maze_small_train.nwb` | 29,207,528 位元組（29.2 MB） | `dcaf3a524e2b2f65f163ee3b07789b8474bdfc6ca66098bc542ab93dff489884` |

## 2. 來源

- **資料集**：Neural Latents Benchmark（NLB）— MC_Maze，**small** 版本、**訓練**切分。
- **取得方式**：從 v2 的工作目錄複製而來（`v2_import/experiments/nlb_regression/data/mc_maze_small_train.nwb`），複製後以 SHA-256 逐一比對確認一致。
- **內容規模**：142 個神經單元、100 次試驗、10 ms 分箱。這是唯一在本地的 NLB 資料；完整的 NLB 資料集**還沒下載**，也還沒驗證格式（見 `docs/V3_V2_INVENTORY.md` 第 7 節）。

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
