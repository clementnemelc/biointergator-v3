---
name: project-map
description: 要找某個函式、腳本或筆記在哪裡、誰用它、上下游是什麼，或在改完任何 .py／.md 之後，用它判斷地圖有沒有過期。
---

# project-map

`docs/CODEMAP.md` 是程式碼地圖，`docs/NOTE_INDEX.md` 是筆記有向圖。兩份都是自動產生的，開頭都寫了「請勿手動編輯」。

## 什麼時候讀哪一份

| 你要找的東西 | 讀這份 | 看哪一段 |
|---|---|---|
| 某個函式／類別在哪個檔、第幾行、簽名、docstring | `CODEMAP.md` | 「全專案符號索引」→「檔案明細」 |
| 這個檔 import 誰、誰 import 這個檔 | `CODEMAP.md` | 「檔案明細」的 `import 誰`／`被誰 import` |
| 有沒有違規：`sys.path.insert`、`import v2_import`、BOM、>500 行 | `CODEMAP.md` | 「警告」 |
| 某份筆記的上游（`produced_by`、`cites`）與下游 | `NOTE_INDEX.md` | 「上下游」 |
| 哪份筆記沒人連、有沒有連到 v2 的參考 | `NOTE_INDEX.md` | 「孤立節點」、「外部參考（v2_import）」 |

## 地圖過期了嗎

```
python tools/build_codemap.py --check
python tools/build_note_index.py --check
```

- `[ok]`：最新，可以直接用。
- `[stale]`：過期了，重跑對應的產生器（不帶 `--check`）再讀。
- `[missing]`：還沒產生，重跑產生器。
- `[violation]`：有人用了 `sys.path.insert` 或 import `v2_import`，先修掉再用。

## 改完之後

```
python tools/build_codemap.py
python tools/build_note_index.py
python tools/lint_notes.py
pytest
```

四項全過才算完成。**不要手動編輯** `docs/CODEMAP.md`、`docs/NOTE_INDEX.md`：重跑產生器會整份覆蓋。

## 一個提醒

地圖過期時最容易誤判「這個函式沒人用」。先用 `--check` 確認 `[ok]`，再下結論。
