自動產生，請勿手動編輯；用 `python tools/build_note_index.py` 更新

# 筆記索引

21 份筆記（active 21）、38 條筆記之間的邊、0 個孤立節點、2 條指向 `v2_import/` 的外部參考。

> 箭頭方向與 `templates/NOTE_RULES.md` 一致：從這份筆記指向它的依據。

## 依 type 分組

### 索引

| 筆記 | status | purpose |
|---|---|---|
| `data/DATA_README.md` | active | data/ 裡有哪些資料、從哪裡來、是不是完整未被改動？ |
| `docs/NEURO_DIRECTIONS/README.md` | active | 果蠅（Drosophila）研究裡「只要功能做到、不管迴路是否跟生物一模一樣」的四個方向怎麼分工，哪一個三天內做得完，各自拿什麼指標比較？ |
| `docs/V3_V2_INVENTORY.md` | active | v2 的哪些資源可以帶到 v3、怎麼帶？哪些只當參考、哪些封存或可刪？ |

### 證據彙整

| 筆記 | status | purpose |
|---|---|---|
| `docs/NEURO_DIRECTIONS/D1_MUSHROOM_BODY.md` | active | 蕈狀體（嗅覺學習）為什麼是「借用迴路」最適合的起點？FlyHash 的基線怎麼重現、建構式生長要跟什麼比、停損點在哪？ |
| `docs/NEURO_DIRECTIONS/D2_CENTRAL_COMPLEX.md` | active | 中央複合體（導航與路徑積分）解決了什麼工程問題、它的核心為什麼難以套進 v3 的閾值網路建構、以及現在該做與不該做什麼？ |
| `docs/NEURO_DIRECTIONS/D3_MOTION_T4T5.md` | active | 視覺運動偵測（T4/T5）為什麼對事件相機有吸引力、它的模型長什麼樣、以及為什麼三天內不建議做？ |
| `docs/NEURO_DIRECTIONS/D4_ESCAPE_COLLISION.md` | active | 逃跑與碰撞迴避（巨纖維）這條線值不值得做？目前文獻查證到什麼程度？ |
| `docs/NOTEBOOK.md` | active | 記錄每個量測與產生它的指令、V1 artifact 的真實參數與負面結果，讓引用數字前有得查。 |
| `docs/V3_INIT_GROWTH_LITREVIEW.md` | active | 「初始化規則」與「生長準則」這兩個方向目前的研究內容是什麼？哪些已擁擠、哪些還有空間？ |
| `docs/V3_NEIGHBORS.md` | active | v3 的組合（凍結已驗證結構＋局部規則＋統一成本表）在文獻裡有沒有直接重疊？KBANN、Tracr、Neural GPU、NALU、閘消去、Forward-Forward、局部損失前向梯度各佔哪個位置、又有什麼限制？ |
| `docs/V3_NOTFOUND_HARDNESS.md` | active | 「找不到」的證據到什麼程度？在閾值網路上，「連權重都找不到」「找不到最小電路」「就算允許任何預測器也學不會」「梯度法特有盲點」這四層最壞情況結果各自說了什麼、又沒說什麼？ |
| `docs/V3_OVERVIEW.md` | active | v3 要做什麼？為了解決什麼問題？這個問題成立嗎？成立的依據是什麼？（2026-11-21 改版：轉向邊緣閉環 BCI） |
| `docs/V3_THRESHOLD_ADVANTAGE.md` | active | 「閾值網路勝過布林電路」在深度、閘數、硬體成本三個層次上分別被證明到什麼程度？v3 在完全指定函數上真正的對手應該是誰？ |
| `docs/V3_WHY_CONSTRUCTIVE.md` | active | 「建構式生長演算法的搜索領域不在梯度下降／EDA 範圍內」這個主張是否成立？作為 v3「為什麼開發」的根基 |

### 結果報告

| 筆記 | status | purpose |
|---|---|---|
| `docs/NEURO_DIRECTIONS/D1_FLYHASH_RESULT.md` | active | D1 蕈狀體方向（FlyHash＋建構式生長）的先導實驗做完了嗎？結論是什麼、接下來怎麼走？ |
| `docs/V3_GROWTH_RULES.md` | active | 把「13 條可以變成生長規則的想法」整理成可執行的工作順序：每條的依據、要長出什麼、限制、成本，以及最後用什麼量測它有沒有用。 |
| `experiments/flyhash/FLYHASH_RESULTS.md` | active | FlyHash 先導實驗每一輪做了什麼、為什麼做、怎麼分組、用什麼判準、得到什麼數字與結論？flyhash_README 的逐項閱讀版。 |
| `experiments/flyhash/flyhash_README.md` | active | 建構式生長的 Kenyon 細胞層，能不能在等位元下勝過 FlyHash（Dasgupta 2017）與資料依賴的雜湊？附三天先導實驗的協定與停損、去留判準。 |
| `experiments/olfaction/OLFACTION_RESULTS.md` | active | 嗅覺擴張層實驗（任務可預測性與接線）每一步做了什麼、怎麼分組、用什麼判準、得到什麼數字與結論？olfaction_README 的逐項閱讀版。 |
| `experiments/olfaction/olfaction_README.md` | active | 擴張層的接線該依資料長出來還是隨機？用果蠅嗅覺受體資料，檢驗「答案取決於任務能否預知、是否線性」，作為小腦、齒狀回之前的正對照。 |

### 規範

| 筆記 | status | purpose |
|---|---|---|
| `AGENTS.md` | active | 給 agent 的入口：v3 是什麼、專案長什麼樣、開工前先讀哪兩份地圖、以及不能違反的硬規則。 |

## 上下游

### `AGENTS.md`

- type：規範｜status：active
- 上游（`produced_by`）：（無）
- 上游（`cites`）：`docs/V3_OVERVIEW.md`
- 下游（誰 `cites` 它）：（無）
- 下游（它產生了誰）：（無）

### `data/DATA_README.md`

- type：索引｜status：active
- 上游（`produced_by`）：（無）
- 上游（`cites`）：`docs/V3_V2_INVENTORY.md`
- 下游（誰 `cites` 它）：（無）
- 下游（它產生了誰）：（無）

### `docs/NEURO_DIRECTIONS/D1_FLYHASH_RESULT.md`

- type：結果報告｜status：active
- 上游（`produced_by`）：（無）
- 上游（`cites`）：`docs/NEURO_DIRECTIONS/D1_MUSHROOM_BODY.md`、`experiments/flyhash/flyhash_README.md`
- 下游（誰 `cites` 它）：（無）
- 下游（它產生了誰）：（無）

### `docs/NEURO_DIRECTIONS/D1_MUSHROOM_BODY.md`

- type：證據彙整｜status：active
- 上游（`produced_by`）：（無）
- 上游（`cites`）：`docs/NEURO_DIRECTIONS/D2_CENTRAL_COMPLEX.md`、`docs/V3_GROWTH_RULES.md`
- 下游（誰 `cites` 它）：`docs/NEURO_DIRECTIONS/D1_FLYHASH_RESULT.md`、`docs/NEURO_DIRECTIONS/D2_CENTRAL_COMPLEX.md`、`docs/NEURO_DIRECTIONS/D4_ESCAPE_COLLISION.md`、`docs/NEURO_DIRECTIONS/README.md`、`experiments/flyhash/flyhash_README.md`、`experiments/olfaction/olfaction_README.md`
- 下游（它產生了誰）：（無）

### `docs/NEURO_DIRECTIONS/D2_CENTRAL_COMPLEX.md`

- type：證據彙整｜status：active
- 上游（`produced_by`）：（無）
- 上游（`cites`）：`docs/NEURO_DIRECTIONS/D1_MUSHROOM_BODY.md`、`docs/NEURO_DIRECTIONS/D3_MOTION_T4T5.md`
- 下游（誰 `cites` 它）：`docs/NEURO_DIRECTIONS/D1_MUSHROOM_BODY.md`、`docs/NEURO_DIRECTIONS/D3_MOTION_T4T5.md`、`docs/NEURO_DIRECTIONS/README.md`
- 下游（它產生了誰）：（無）

### `docs/NEURO_DIRECTIONS/D3_MOTION_T4T5.md`

- type：證據彙整｜status：active
- 上游（`produced_by`）：（無）
- 上游（`cites`）：`docs/NEURO_DIRECTIONS/D2_CENTRAL_COMPLEX.md`、`docs/V3_GROWTH_RULES.md`
- 下游（誰 `cites` 它）：`docs/NEURO_DIRECTIONS/D2_CENTRAL_COMPLEX.md`、`docs/NEURO_DIRECTIONS/README.md`
- 下游（它產生了誰）：（無）

### `docs/NEURO_DIRECTIONS/D4_ESCAPE_COLLISION.md`

- type：證據彙整｜status：active
- 上游（`produced_by`）：（無）
- 上游（`cites`）：`docs/NEURO_DIRECTIONS/D1_MUSHROOM_BODY.md`
- 下游（誰 `cites` 它）：`docs/NEURO_DIRECTIONS/README.md`
- 下游（它產生了誰）：（無）

### `docs/NEURO_DIRECTIONS/README.md`

- type：索引｜status：active
- 上游（`produced_by`）：（無）
- 上游（`cites`）：`docs/NEURO_DIRECTIONS/D1_MUSHROOM_BODY.md`、`docs/NEURO_DIRECTIONS/D2_CENTRAL_COMPLEX.md`、`docs/NEURO_DIRECTIONS/D3_MOTION_T4T5.md`、`docs/NEURO_DIRECTIONS/D4_ESCAPE_COLLISION.md`
- 下游（誰 `cites` 它）：（無）
- 下游（它產生了誰）：（無）

### `docs/NOTEBOOK.md`

- type：證據彙整｜status：active
- 上游（`produced_by`）：（無）
- 上游（`cites`）：（無）
- 下游（誰 `cites` 它）：`docs/V3_V2_INVENTORY.md`
- 下游（它產生了誰）：（無）

### `docs/V3_GROWTH_RULES.md`

- type：結果報告｜status：active
- 上游（`produced_by`）：（無）
- 上游（`cites`）：`docs/V3_NEIGHBORS.md`、`docs/V3_NOTFOUND_HARDNESS.md`、`docs/V3_WHY_CONSTRUCTIVE.md`
- 下游（誰 `cites` 它）：`docs/NEURO_DIRECTIONS/D1_MUSHROOM_BODY.md`、`docs/NEURO_DIRECTIONS/D3_MOTION_T4T5.md`、`experiments/flyhash/FLYHASH_RESULTS.md`、`experiments/flyhash/flyhash_README.md`
- 下游（它產生了誰）：（無）

### `docs/V3_INIT_GROWTH_LITREVIEW.md`

- type：證據彙整｜status：active
- 上游（`produced_by`）：（無）
- 上游（`cites`）：`docs/V3_WHY_CONSTRUCTIVE.md`
- 下游（誰 `cites` 它）：`docs/V3_NEIGHBORS.md`、`docs/V3_NOTFOUND_HARDNESS.md`、`docs/V3_OVERVIEW.md`
- 下游（它產生了誰）：（無）

### `docs/V3_NEIGHBORS.md`

- type：證據彙整｜status：active
- 上游（`produced_by`）：（無）
- 上游（`cites`）：`docs/V3_INIT_GROWTH_LITREVIEW.md`、`docs/V3_NOTFOUND_HARDNESS.md`、`docs/V3_WHY_CONSTRUCTIVE.md`
- 下游（誰 `cites` 它）：`docs/V3_GROWTH_RULES.md`、`docs/V3_THRESHOLD_ADVANTAGE.md`
- 下游（它產生了誰）：（無）

### `docs/V3_NOTFOUND_HARDNESS.md`

- type：證據彙整｜status：active
- 上游（`produced_by`）：（無）
- 上游（`cites`）：`docs/V3_INIT_GROWTH_LITREVIEW.md`、`docs/V3_WHY_CONSTRUCTIVE.md`
- 下游（誰 `cites` 它）：`docs/V3_GROWTH_RULES.md`、`docs/V3_NEIGHBORS.md`、`docs/V3_THRESHOLD_ADVANTAGE.md`
- 下游（它產生了誰）：（無）

### `docs/V3_OVERVIEW.md`

- type：證據彙整｜status：active
- 上游（`produced_by`）：（無）
- 上游（`cites`）：`docs/V3_INIT_GROWTH_LITREVIEW.md`、`docs/V3_WHY_CONSTRUCTIVE.md`
- 下游（誰 `cites` 它）：`AGENTS.md`、`docs/V3_V2_INVENTORY.md`
- 下游（它產生了誰）：（無）

### `docs/V3_THRESHOLD_ADVANTAGE.md`

- type：證據彙整｜status：active
- 上游（`produced_by`）：（無）
- 上游（`cites`）：`docs/V3_NEIGHBORS.md`、`docs/V3_NOTFOUND_HARDNESS.md`、`docs/V3_WHY_CONSTRUCTIVE.md`
- 下游（誰 `cites` 它）：（無）
- 下游（它產生了誰）：（無）

### `docs/V3_V2_INVENTORY.md`

- type：索引｜status：active
- 上游（`produced_by`）：（無）
- 上游（`cites`）：`docs/NOTEBOOK.md`、`docs/V3_OVERVIEW.md`
- 下游（誰 `cites` 它）：`data/DATA_README.md`
- 下游（它產生了誰）：（無）

### `docs/V3_WHY_CONSTRUCTIVE.md`

- type：證據彙整｜status：active
- 上游（`produced_by`）：（無）
- 上游（`cites`）：（無）
- 下游（誰 `cites` 它）：`docs/V3_GROWTH_RULES.md`、`docs/V3_INIT_GROWTH_LITREVIEW.md`、`docs/V3_NEIGHBORS.md`、`docs/V3_NOTFOUND_HARDNESS.md`、`docs/V3_OVERVIEW.md`、`docs/V3_THRESHOLD_ADVANTAGE.md`
- 下游（它產生了誰）：（無）

### `experiments/flyhash/FLYHASH_RESULTS.md`

- type：結果報告｜status：active
- 上游（`produced_by`）：（無）
- 上游（`cites`）：`docs/V3_GROWTH_RULES.md`、`experiments/flyhash/flyhash_README.md`
- 下游（誰 `cites` 它）：（無）
- 下游（它產生了誰）：（無）

### `experiments/flyhash/flyhash_README.md`

- type：結果報告｜status：active
- 上游（`produced_by`）：（無）
- 上游（`cites`）：`docs/NEURO_DIRECTIONS/D1_MUSHROOM_BODY.md`、`docs/V3_GROWTH_RULES.md`
- 下游（誰 `cites` 它）：`docs/NEURO_DIRECTIONS/D1_FLYHASH_RESULT.md`、`experiments/flyhash/FLYHASH_RESULTS.md`、`experiments/olfaction/olfaction_README.md`
- 下游（它產生了誰）：（無）

### `experiments/olfaction/OLFACTION_RESULTS.md`

- type：結果報告｜status：active
- 上游（`produced_by`）：（無）
- 上游（`cites`）：`experiments/olfaction/olfaction_README.md`
- 下游（誰 `cites` 它）：（無）
- 下游（它產生了誰）：（無）

### `experiments/olfaction/olfaction_README.md`

- type：結果報告｜status：active
- 上游（`produced_by`）：（無）
- 上游（`cites`）：`docs/NEURO_DIRECTIONS/D1_MUSHROOM_BODY.md`、`experiments/flyhash/flyhash_README.md`
- 下游（誰 `cites` 它）：`experiments/olfaction/OLFACTION_RESULTS.md`
- 下游（它產生了誰）：（無）

## 孤立節點

沒有任何連入或連出的筆記：

（無）

## 外部參考（v2_import）

這些邊的終點是 `v2_import/` 裡的檔案。它們是 v2 的冷凍副本，**不是這張圖的節點**（lint 不會檢查它們，這裡也沒有它們的 frontmatter），所以獨立列出來，而不是當成節點畫進圖裡。

| 來源筆記 | 欄位 | 目標 |
|---|---|---|
| `docs/V3_OVERVIEW.md` | `cites` | `v2_import/docs/NLB_DRIFT_LOCAL_READOUT.md` |
| `docs/V3_V2_INVENTORY.md` | `cites` | `v2_import/docs/NLB_DRIFT_LOCAL_READOUT.md` |

## 其他非筆記目標

指向既不是筆記、也不在 `v2_import/` 的檔案（例如腳本）：

| 來源筆記 | 欄位 | 目標 |
|---|---|---|
| `experiments/flyhash/FLYHASH_RESULTS.md` | `cites` | `templates/可刪_EXPERIMENT_RESULT_TEMPLATE.md` |
| `experiments/flyhash/flyhash_README.md` | `produced_by` | `experiments/flyhash/grow.py` |
| `experiments/flyhash/flyhash_README.md` | `produced_by` | `experiments/flyhash/report.py` |
| `experiments/flyhash/flyhash_README.md` | `produced_by` | `experiments/flyhash/run_baseline.py` |
| `experiments/flyhash/flyhash_README.md` | `produced_by` | `experiments/flyhash/supplement.py` |
| `experiments/flyhash/flyhash_README.md` | `produced_by` | `experiments/flyhash/supplement3.py` |
| `experiments/flyhash/flyhash_README.md` | `produced_by` | `experiments/flyhash/supplement4.py` |
| `experiments/olfaction/OLFACTION_RESULTS.md` | `cites` | `templates/可刪_EXPERIMENT_RESULT_TEMPLATE.md` |
| `experiments/olfaction/olfaction_README.md` | `produced_by` | `experiments/olfaction/evalf.py` |
| `experiments/olfaction/olfaction_README.md` | `produced_by` | `experiments/olfaction/f.py` |
| `experiments/olfaction/olfaction_README.md` | `produced_by` | `experiments/olfaction/g2.py` |
| `experiments/olfaction/olfaction_README.md` | `produced_by` | `experiments/olfaction/olf.py` |
| `experiments/olfaction/olfaction_README.md` | `produced_by` | `experiments/olfaction/week1.py` |
| `experiments/olfaction/olfaction_README.md` | `produced_by` | `experiments/olfaction/week2.py` |

## 關係圖（status: active）

```mermaid
graph LR
    n0["AGENTS"]
    n1["DATA_README"]
    n2["D1_FLYHASH_RESULT"]
    n3["D1_MUSHROOM_BODY"]
    n4["D2_CENTRAL_COMPLEX"]
    n5["D3_MOTION_T4T5"]
    n6["D4_ESCAPE_COLLISION"]
    n7["docs/NEURO_DIRECTIONS/README"]
    n8["NOTEBOOK"]
    n9["V3_GROWTH_RULES"]
    n10["V3_INIT_GROWTH_LITREVIEW"]
    n11["V3_NEIGHBORS"]
    n12["V3_NOTFOUND_HARDNESS"]
    n13["V3_OVERVIEW"]
    n14["V3_THRESHOLD_ADVANTAGE"]
    n15["V3_V2_INVENTORY"]
    n16["V3_WHY_CONSTRUCTIVE"]
    n17["FLYHASH_RESULTS"]
    n18["flyhash_README"]
    n19["OLFACTION_RESULTS"]
    n20["olfaction_README"]
    n0 --> n13
    n1 --> n15
    n2 --> n3
    n2 --> n18
    n3 --> n4
    n3 --> n9
    n4 --> n3
    n4 --> n5
    n5 --> n4
    n5 --> n9
    n6 --> n3
    n7 --> n3
    n7 --> n4
    n7 --> n5
    n7 --> n6
    n9 --> n11
    n9 --> n12
    n9 --> n16
    n10 --> n16
    n11 --> n10
    n11 --> n12
    n11 --> n16
    n12 --> n10
    n12 --> n16
    n13 --> n10
    n13 --> n16
    n14 --> n11
    n14 --> n12
    n14 --> n16
    n15 --> n8
    n15 --> n13
    n17 --> n9
    n17 --> n18
    n18 --> n3
    n18 --> n9
    n19 --> n20
    n20 --> n3
    n20 --> n18
```
