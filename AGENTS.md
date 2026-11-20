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

v3 是**邊緣閉環 BCI 運動解碼的成本比較研究**，第一個硬體目標是 FPGA。用統一的成本表（準確度、FPGA 資源與延遲、功率推算、重新校準成本）比較線性、SNN、梯度與建構式解碼器。

- **主要任務**：NeuroBench 猴子運動預測、FALCON；MC_Maze small 當先導。
- **主問題**：B1 量化線性加因果平滑是否和 SNN 一樣便宜；B2 建構式初始化與局部更新是否在少量資料的重新校準時佔優。
- **布林任務**（4×4 乘法器、IWLS 2020）只用來驗證演算法；**Stringer 線已凍結**，不要再投入。
- 運算數的算法要和 Hueber et al. 2023 的表一致，否則不能和既有 SNN 數字比較。

詳見 `docs/V3_OVERVIEW.md`。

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
- **新增依賴一律寫進 `pyproject.toml` 的分組**（`dev`／`bench`／`falcon`／`fpga`），不要只在終端機 `pip install`；安裝用 `pip install -e .[dev,bench]`。需要新分組或非 pip 軟體（Docker、WSL+ABC、Vivado）時，先在回報裡說明用途再加。pip 安裝失敗時不要硬修，回報後改用 Python 3.12 的獨立虛擬環境。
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
