---
type: 規範
purpose: 給 agent 的入口：v3 是什麼、專案長什麼樣、開工前先讀哪兩份地圖、以及不能違反的硬規則。
summary: |
  v3 是邊緣閉環 BCI 解碼的成本比較研究，以 FPGA 為第一個目標。
  開工前先讀 docs/CODEMAP.md 與 docs/NOTE_INDEX.md 的相關部分；改完依序跑 build_codemap、build_note_index、lint_notes、pytest。
status: active
date: 2026-11-21
cites: ["[[V3_OVERVIEW]]"]
---

# v3：給 agent 的入口

## 30 秒版

v3 是**邊緣閉環 BCI 解碼的成本比較研究**：在布林任務光譜上比較「建構式結構初始化／生長」、「梯度訓練加剪枝」、「EDA 合成」三類方法，統一用 FPGA 成本表評估（LUT、延遲、突觸、訓練成本）。FPGA 是第一個目標。詳見 `docs/V3_OVERVIEW.md`。

## 頂層資料夾

| 資料夾 | 放什麼 |
|---|---|
| `src/bi3/` | 套件本體：data／tasks／construct／baselines／model／cost／stats／eda／report |
| `tests/` | pytest；測試一律用 `workdir` fixture |
| `tools/` | 三支工具：codemap、note index、lint |
| `docs/` | 筆記，加上兩份自動產生的地圖（`CODEMAP.md`、`NOTE_INDEX.md`） |
| `data/` | 資料；`data/raw/` 不入 git（來源與 SHA-256 見 `data/DATA_README.md`） |
| `experiments/` | 一次性的研究腳本與結果 |
| `templates/` | `NOTE_RULES.md` 與筆記範本 |
| `v2_import/` | v2 的唯讀冷凍快照，不准 import（見 `v2_import/V2_IMPORT_README.md`） |
| `.agents/skills/` | 專案 skill `project-map`：什麼時候讀哪份地圖 |
| `.tmp/` | 暫存與任務單（`.tmp/tasks/`），不入 git |
| `.obsidian/` | Obsidian 設定；只追蹤 `graph.json`、`community-plugins.json`、`extended-graph/data.json` |

## 開始工作前

1. 先讀 `docs/CODEMAP.md`：「全專案符號索引」找函式，「檔案明細」看簽名與誰用它。
2. 再讀 `docs/NOTE_INDEX.md`：「上下游」看相關筆記的上游與下游。
3. **不要為了找一個函式而逐檔開啟整個專案。**

## 硬規則

- 不准 import `v2_import/`；不准 `sys.path.insert`。需要的函式重寫到 `src/bi3/` 並附測試。
- 檔案一律 **UTF-8、無 BOM、LF**；寫檔用 Python（`open(..., 'w', encoding='utf-8', newline='\n')`），不要用 PowerShell 的 `Set-Content`／`Out-File`。
- 建立 `.md` 前先讀 `templates/NOTE_RULES.md`；任務單放 `.tmp/tasks/`，不寫 frontmatter，用完刪除。
- 測試用 `workdir` fixture，**不要用 `tmp_path`／`tempfile.mkdtemp`**：Python 3.13 起 `0o700` 資料夾在 Windows 繼承不到 ACL，這個 sandbox 下寫不進去（見 `tests/conftest.py`）。

## 改完之後

依序執行，全部通過才算完成：

```
python tools/build_codemap.py
python tools/build_note_index.py
python tools/lint_notes.py
pytest
```

`--check` 不寫檔，只判斷地圖是否過期（`[ok]`／`[stale]`／`[missing]`）；有人用了 `sys.path.insert` 或 import `v2_import` 時，`build_codemap.py --check` 會以 `[violation]` 失敗。
