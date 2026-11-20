# 筆記規則（agent 建立 .md 前必讀）

這份規則讓每一份 .md 都說得出「為什麼存在、結論是什麼、從哪裡來」，
Obsidian 關係圖靠 frontmatter 裡的連結畫出上下游。範本：`templates/note.md`。

## 1. 先判斷要不要寫成筆記

| 檔案 | 怎麼處理 |
|---|---|
| 結果報告、證據彙整、索引、簡報配套、交接、對外文件、規範 | 照本規則寫 frontmatter，進關係圖 |
| 給 agent 的任務單、指示、一次性計畫 | **不寫 frontmatter**，放 `.tmp/tasks/`，用完即刪 |

- 任務單裡的判定標準，要先抄進 `experiments/<study>/README.md` 再執行，任務單才能刪。
- 放哪個資料夾依 `docs/FOLDER_CONVENTIONS.md`。**不要放在專案根目錄。**

## 2. frontmatter 欄位

| 欄位 | 必填 | 寫什麼 |
|---|---|---|
| `type` | ✅ | `結果報告`｜`證據彙整`｜`索引`｜`簡報配套`｜`交接`｜`對外文件`｜`規範`（給 agent 或人遵守的長期規則與說明，例如 AGENTS.md） |
| `purpose` | ✅ | **問題**：這份為什麼存在，一句話 |
| `summary` | ✅ | **答案**：1–3 句結論＋關鍵數字 |
| `status` | ✅ | `active` 有效｜`history` 過程紀錄，已被後續推進｜`superseded` 已被取代，不要引用 |
| `date` | ✅ | `YYYY-MM-DD` |
| `produced_by` | | 橘線：產生它的腳本或結果檔，例 `["[[rcg_mult4.py]]"]` |
| `cites` | | 藍線：用到內容的其他筆記，例 `["[[RCG_ALU_PHASE1]]"]` |

沒有連結就寫 `[]` 或整行省略。其他欄位（例如 `todo`）可以加。

## 3. 規則

1. 連結一律寫成 `"[[檔名]]"`。反引號路徑 `` `a/b.md` `` 不算連結，圖上看不到。
2. 檔名不唯一時寫路徑：`"[[experiments/rcg/README]]"`（`README.md` 到處都有）。
3. 連結只寫在**新檔**，指向它的上游；不要回頭改上游檔。
4. 唯一例外：新檔取代舊檔時，把舊檔的 `status` 改成 `superseded`。
5. 不要 `cites` 一份 `superseded` 的筆記。
6. `summary` 裡的數字必須在內文出現過。
7. 簡報、PDF 等交付物只留最新版，舊版移到同資料夾的 `archive/`。

## 4. 寫完後檢查

```
C:\Users\yolona\miniconda3\python.exe tools/lint_notes.py
```

有 `ERROR` 就修到沒有為止。`WARN` 要看過，判斷是否需要處理。

## 5. 在 Obsidian 裡怎麼讀

箭頭從新檔指向它的依據（跟論文引用一樣）。Extended Graph 依欄位上色：
`produced_by` 橘、`cites` 藍；`superseded` 的筆記可用 `status` 篩掉或變灰。
