---
type: 規範
purpose: v2_import/ 這個資料夾是什麼、v3 的程式可以怎麼用它？
summary: |
  v2 的唯讀參考區：只放 v2 有、v3 沒有的東西（引擎、研究腳本、NLB 規格）。
  v3 已經有自己的那一份就不留在這裡，避免同名重複；v3 的程式不准 import 它。
status: active
date: 2026-11-21
produced_by: []
cites: []
---

# v2_import/：唯讀參考區

這裡是 v2（`C:\Users\yolona\Desktop\biointergator-v2`，git tag `v2-final`）的**冷凍快照**，只放 v3 會參考、但 v3 沒有自己一份的東西。用途是查閱與比對，**不是**一個可以拿來執行的套件。

## 規則

1. **唯讀**：不要修改、移動或刪除這個資料夾裡的任何檔案。要改東西請改 `src/bi3/`。
2. **不准 import**：v3 的程式（`src/`、`tests/`、`tools/`、`experiments/`）不准 `import v2_import`、不准把它的路徑放進 `sys.path`（**不准 `sys.path.insert`**）。`tools/build_codemap.py --check` 會把違規當成失敗。
3. **要用的話就重寫**：需要的函式請重寫或抽到 `src/bi3/` 對應的子套件，並附上測試。判斷「哪些可以原樣帶、哪些要改寫」見 `docs/V3_V2_INVENTORY.md`。

## 為什麼要這樣規定

v2 有 71 支腳本靠 `sys.path.insert` 做非正式 import，最長的依賴鏈有 4 層（`threshold_limit.py` → `constructive_advantage.py` → `stringer_constructive.py` → `constructive_vs_pruning.py` → `local_digits.py`），任何一環搬動就斷。v3 不重複這個模式：相依關係只走 `src/bi3/` 的正式套件邊界。

## 內容

- `biointegrator/`：v2 引擎、成本、結構、IO、生長與可塑性模組（多數只是參考）。
- `experiments/`：v2 的研究腳本（RCG、Stringer、threshold_limit、NLB 等）。
- `docs/NLB_DRIFT_LOCAL_READOUT.md`：v2 的事前登記規格，刻意只留這一份當參考。

## 為什麼這裡沒有 `tools/`、`templates/`、`docs/reference/`

那三份 v3 都已經有自己的版本（`tools/lint_notes.py`、`templates/`、`docs/`）。留在這裡只會產生同名檔案，在 Obsidian 圖上撞名，也讓「哪一份才是有效的」變得不明確，所以已移除。v2 的原版仍在 v2 本身（tag `v2-final`），要逐字對照時去那裡看。

同理，`experiments/nlb_regression/data/mc_maze_small_train.nwb`（29 MB）也不再放一份：v3 用的是 `data/raw/` 那一份，來源與 SHA-256 記在 `data/DATA_README.md`。
