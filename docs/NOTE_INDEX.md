自動產生，請勿手動編輯；用 `python tools/build_note_index.py` 更新

# 筆記索引

6 份筆記（active 6）、5 條筆記之間的邊、1 個孤立節點、1 條指向 `v2_import/` 的外部參考。

> 箭頭方向與 `templates/NOTE_RULES.md` 一致：從這份筆記指向它的依據。

## 依 type 分組

### 索引

| 筆記 | status | purpose |
|---|---|---|
| `data/README.md` | active | data/ 裡有哪些資料、從哪裡來、是不是完整未被改動？ |
| `docs/V3_V2_INVENTORY.md` | active | v2 的哪些資源可以帶到 v3、怎麼帶？哪些只當參考、哪些封存或可刪？ |

### 證據彙整

| 筆記 | status | purpose |
|---|---|---|
| `docs/NOTEBOOK.md` | active | 記錄每個量測與產生它的指令、V1 artifact 的真實參數與負面結果，讓引用數字前有得查。 |
| `docs/V3_INIT_GROWTH_LITREVIEW.md` | active | 「初始化規則」與「生長準則」這兩個方向目前的研究內容是什麼？哪些已擁擠、哪些還有空間？ |
| `docs/V3_OVERVIEW.md` | active | v3 暫定整理：要做什麼？為了解決什麼問題？這個問題成立嗎？成立的依據是什麼？ |
| `docs/V3_WHY_CONSTRUCTIVE.md` | active | 「建構式生長演算法的搜索領域不在梯度下降／EDA 範圍內」這個主張是否成立？作為 v3「為什麼開發」的根基 |

## 上下游

### `data/README.md`

- type：索引｜status：active
- 上游（`produced_by`）：（無）
- 上游（`cites`）：（無）
- 下游（誰 `cites` 它）：（無）
- 下游（它產生了誰）：（無）

### `docs/NOTEBOOK.md`

- type：證據彙整｜status：active
- 上游（`produced_by`）：（無）
- 上游（`cites`）：（無）
- 下游（誰 `cites` 它）：`docs/V3_V2_INVENTORY.md`
- 下游（它產生了誰）：（無）

### `docs/V3_INIT_GROWTH_LITREVIEW.md`

- type：證據彙整｜status：active
- 上游（`produced_by`）：（無）
- 上游（`cites`）：`docs/V3_WHY_CONSTRUCTIVE.md`
- 下游（誰 `cites` 它）：`docs/V3_OVERVIEW.md`
- 下游（它產生了誰）：（無）

### `docs/V3_OVERVIEW.md`

- type：證據彙整｜status：active
- 上游（`produced_by`）：（無）
- 上游（`cites`）：`docs/V3_INIT_GROWTH_LITREVIEW.md`、`docs/V3_WHY_CONSTRUCTIVE.md`
- 下游（誰 `cites` 它）：`docs/V3_V2_INVENTORY.md`
- 下游（它產生了誰）：（無）

### `docs/V3_V2_INVENTORY.md`

- type：索引｜status：active
- 上游（`produced_by`）：（無）
- 上游（`cites`）：`docs/NOTEBOOK.md`、`docs/V3_OVERVIEW.md`
- 下游（誰 `cites` 它）：（無）
- 下游（它產生了誰）：（無）

### `docs/V3_WHY_CONSTRUCTIVE.md`

- type：證據彙整｜status：active
- 上游（`produced_by`）：（無）
- 上游（`cites`）：（無）
- 下游（誰 `cites` 它）：`docs/V3_INIT_GROWTH_LITREVIEW.md`、`docs/V3_OVERVIEW.md`
- 下游（它產生了誰）：（無）

## 孤立節點

沒有任何連入或連出的筆記：

- `data/README.md`（索引，active）

## 外部參考（v2_import）

這些邊的終點是 `v2_import/` 裡的檔案。它們是 v2 的冷凍副本，**不是這張圖的節點**（lint 不會檢查它們，這裡也沒有它們的 frontmatter），所以獨立列出來，而不是當成節點畫進圖裡。

| 來源筆記 | 欄位 | 目標 |
|---|---|---|
| `docs/V3_V2_INVENTORY.md` | `cites` | `v2_import/docs/NLB_DRIFT_LOCAL_READOUT.md` |

## 關係圖（status: active）

```mermaid
graph LR
    n0["data/README"]
    n1["NOTEBOOK"]
    n2["V3_INIT_GROWTH_LITREVIEW"]
    n3["V3_OVERVIEW"]
    n4["V3_V2_INVENTORY"]
    n5["V3_WHY_CONSTRUCTIVE"]
    n2 --> n5
    n3 --> n2
    n3 --> n5
    n4 --> n1
    n4 --> n3
```
