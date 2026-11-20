自動產生，請勿手動編輯；用 `python tools/build_codemap.py` 更新

# 程式碼地圖

掃描 `src`、`tests`、`tools`、`experiments`；排除 `v2_import/`、`.tmp/`、`data/`。共 14 個 `.py`、62 個類別／函式。

> 要找某個函式：先看下面的「警告」與「全專案符號索引」，再跳到「檔案明細」。

## 警告

### 使用 `sys.path.insert`（會讓 `--check` 失敗）

（無）

### import `v2_import`（會讓 `--check` 失敗）

（無）

### 帶 BOM 的檔案

（無）

### 超過 500 行的檔案

（無）

### 沒有 docstring 的公開函式（按檔案）

| 檔案 | 數量 |
|---|---:|
| `tests/test_build_codemap.py` | 26 |
| `tools/lint_notes.py` | 3 |

### 無法用 `ast` 解析的檔案

（無）

## 全專案符號索引

| 符號 | 種類 | 位置 | 說明 |
|---|---|---|---|
| `workdir` | function | `tests/conftest.py:32` | A fresh, empty, writable directory named after the test, inside the repo. |
| `load_tool` | function | `tests/test_build_codemap.py:10` | Load tools/build_codemap.py by path, without touching sys.path. |
| `line_of` | function | `tests/test_build_codemap.py:68` | 1-based line number of the line that starts with needle. |
| `make_project` | function | `tests/test_build_codemap.py:76` | Write the fake project and return its root. |
| `write_py` | function | `tests/test_build_codemap.py:90` | Write a Python source file with LF newlines. |
| `infos_for` | function | `tests/test_build_codemap.py:97` | Analyse the fake project and return {path: info}. |
| `run` | function | `tests/test_build_codemap.py:104` | Call the tool's main() with --root. |
| `project` | function | `tests/test_build_codemap.py:110` | The fake project, built in the repo's writable scratch dir (see conftest). |
| `test_functions_and_line_numbers` | function | `tests/test_build_codemap.py:118` | （無說明） |
| `test_class_and_methods_listed_with_lines` | function | `tests/test_build_codemap.py:128` | （無說明） |
| `test_signatures` | function | `tests/test_build_codemap.py:139` | （無說明） |
| `test_docstring_first_line_and_missing` | function | `tests/test_build_codemap.py:149` | （無說明） |
| `test_line_count` | function | `tests/test_build_codemap.py:157` | （無說明） |
| `test_internal_imports_resolved_to_paths` | function | `tests/test_build_codemap.py:165` | （無說明） |
| `test_stdlib_imports_are_not_listed` | function | `tests/test_build_codemap.py:172` | （無說明） |
| `test_reverse_index` | function | `tests/test_build_codemap.py:177` | （無說明） |
| `test_relative_import_resolves` | function | `tests/test_build_codemap.py:186` | （無說明） |
| `test_from_import_with_several_names_records_every_submodule` | function | `tests/test_build_codemap.py:193` | （無說明） |
| `test_relative_import_two_levels_up` | function | `tests/test_build_codemap.py:203` | （無說明） |
| `test_from_import_of_a_plain_name_falls_back_to_the_package` | function | `tests/test_build_codemap.py:210` | （無說明） |
| `test_import_as_alias_is_resolved` | function | `tests/test_build_codemap.py:216` | （無說明） |
| `test_bom_file_is_parsed_and_warned` | function | `tests/test_build_codemap.py:225` | （無說明） |
| `test_large_file_warning` | function | `tests/test_build_codemap.py:236` | （無說明） |
| `test_undocumented_public_function_count` | function | `tests/test_build_codemap.py:247` | （無說明） |
| `test_excluded_dirs_are_not_scanned` | function | `tests/test_build_codemap.py:255` | （無說明） |
| `test_output_starts_with_the_generated_at_notice` | function | `tests/test_build_codemap.py:269` | （無說明） |
| `test_check_passes_when_fresh` | function | `tests/test_build_codemap.py:276` | （無說明） |
| `test_check_detects_missing_output` | function | `tests/test_build_codemap.py:283` | （無說明） |
| `test_check_detects_stale_output` | function | `tests/test_build_codemap.py:288` | （無說明） |
| `test_check_detects_sys_path_insert` | function | `tests/test_build_codemap.py:298` | （無說明） |
| `test_check_detects_v2_import` | function | `tests/test_build_codemap.py:310` | （無說明） |
| `test_violations_are_in_the_warnings_section` | function | `tests/test_build_codemap.py:322` | （無說明） |
| `test_render_is_deterministic` | function | `tests/test_build_codemap.py:333` | （無說明） |
| `test_written_file_is_byte_identical_across_runs` | function | `tests/test_build_codemap.py:341` | （無說明） |
| `test_import_bi3` | function | `tests/test_smoke.py:11` | The package itself imports. |
| `test_import_subpackage` | function | `tests/test_smoke.py:18` | Every subpackage imports and carries a docstring. |
| `test_expected_subpackages_exist` | function | `tests/test_smoke.py:24` | bi3.__all__ lists exactly the intended subpackages. |
| `iter_py_files` | function | `tools/build_codemap.py:32` | Every .py under the scanned dirs, as root-relative paths, sorted. |
| `module_names` | function | `tools/build_codemap.py:47` | Dotted names this file can be imported as (src/ layout plus top-level script). |
| `first_line` | function | `tools/build_codemap.py:69` | First line of a docstring, or None if there is none. |
| `signature` | function | `tools/build_codemap.py:77` | Reconstruct the parameter signature, e.g. (a, b=1, *args, c, **kw). |
| `symbols_of` | function | `tools/build_codemap.py:108` | Top-level classes and functions, plus each class's methods. |
| `imports_of` | function | `tools/build_codemap.py:131` | Every import statement, with its line, as written. |
| `is_sys_path_insert` | function | `tools/build_codemap.py:147` | Match the exact sys.path.insert(...) call shape. |
| `is_v2_import` | function | `tools/build_codemap.py:159` | True if this import node pulls in v2_import (a hard-rule violation). |
| `build_index` | function | `tools/build_codemap.py:171` | Dotted module name -> file. First file wins, in sorted order (deterministic). |
| `resolve` | function | `tools/build_codemap.py:180` | Resolve an absolute module name, allowing truncation to a parent package. |
| `ascend` | function | `tools/build_codemap.py:194` | Base package for a relative import: drop (level - 1) trailing components. |
| `resolve_from` | function | `tools/build_codemap.py:203` | Resolve every target of a `from base import a, b` import. |
| `analyse` | function | `tools/build_codemap.py:225` | Read and parse one file's worth of facts: symbols, imports, violations. |
| `reverse_index` | function | `tools/build_codemap.py:286` | Map each file to the sorted list of files that import it. |
| `undoc_public` | function | `tools/build_codemap.py:296` | Count public functions and methods that have no docstring. |
| `_cell` | function | `tools/build_codemap.py:307` | Make a value safe inside a Markdown table cell. |
| `_none` | function | `tools/build_codemap.py:312` | Render an empty list of findings as （無）. |
| `render` | function | `tools/build_codemap.py:317` | Render the whole CODEMAP.md document as a string. |
| `main` | function | `tools/build_codemap.py:425` | Command-line entry point; returns the process exit code. |
| `skipped` | function | `tools/lint_notes.py:26` | （無說明） |
| `parse_frontmatter` | function | `tools/lint_notes.py:30` | Return (fields, body) or (None, text). Handles key: value, [..] lists, \| blocks. |
| `Resolver` | class | `tools/lint_notes.py:51` | Resolve [[target]] the way Obsidian does: by path suffix, else by file name. |
| `__init__` | method | `tools/lint_notes.py:54` | （無說明） |
| `find` | method | `tools/lint_notes.py:58` | （無說明） |
| `main` | function | `tools/lint_notes.py:72` | （無說明） |

## 總覽

| 檔案 | 行數 | 說明 | 符號數 |
|---|---:|---|---:|
| `src/bi3/__init__.py` | 13 | bi3：v3 的成本比較研究骨架（資料、任務、建構式、基線、模型、成本、統計、EDA、報告）。 | 0 |
| `src/bi3/baselines/__init__.py` | 1 | 基線：ridge/Wiener、Rb-q4、TreeLUT、Tsetlin、LAD、LogicNets/Brevitas。 | 0 |
| `src/bi3/construct/__init__.py` | 1 | 建構式演算法：RCG 立方覆蓋、統計式結構初始化、殘差＋發火生長。 | 0 |
| `src/bi3/cost/__init__.py` | 1 | 成本計算：LUT、延遲、突觸/神經元、fan-in/out、footprint、有效 AC、訓練成本。 | 0 |
| `src/bi3/eda/__init__.py` | 1 | EDA 流程：ABC 合成到 LUT、Vivado 報告解析。 | 0 |
| `src/bi3/model/__init__.py` | 1 | 模型格式與匯出：矩陣式權重加上 BLIF/Verilog/NIR。 | 0 |
| `src/bi3/report/__init__.py` | 1 | 統一成本表與報告產出。 | 0 |
| `src/bi3/stats/__init__.py` | 1 | 統計與判準：Holm、配對 t、非劣檢定、bootstrap、Pareto。 | 0 |
| `src/bi3/tasks/__init__.py` | 1 | 布林任務定義與評估：真值表、4×4 乘法器、IWLS 2020。 | 0 |
| `tests/conftest.py` | 46 | Shared pytest fixtures. | 1 |
| `tests/test_build_codemap.py` | 348 | Tests for tools/build_codemap.py against a small fake project built in the repo's scratch dir. | 33 |
| `tests/test_smoke.py` | 28 | Smoke test: bi3 and every subpackage import, and each one is documented. | 3 |
| `tools/build_codemap.py` | 477 | Build docs/CODEMAP.md: where every function lives, what it does, and who uses it. | 19 |
| `tools/lint_notes.py` | 135 | Check note frontmatter against templates/NOTE_RULES.md. | 6 |

## 檔案明細

### `src/bi3/__init__.py`

- 行數：13
- 模組說明：bi3：v3 的成本比較研究骨架（資料、任務、建構式、基線、模型、成本、統計、EDA、報告）。
- import 誰（repo 內）：（無）
- 被誰 import：`tests/test_smoke.py`

（沒有頂層類別或函式）

### `src/bi3/baselines/__init__.py`

- 行數：1
- 模組說明：基線：ridge/Wiener、Rb-q4、TreeLUT、Tsetlin、LAD、LogicNets/Brevitas。
- import 誰（repo 內）：（無）
- 被誰 import：（無）

（沒有頂層類別或函式）

### `src/bi3/construct/__init__.py`

- 行數：1
- 模組說明：建構式演算法：RCG 立方覆蓋、統計式結構初始化、殘差＋發火生長。
- import 誰（repo 內）：（無）
- 被誰 import：（無）

（沒有頂層類別或函式）

### `src/bi3/cost/__init__.py`

- 行數：1
- 模組說明：成本計算：LUT、延遲、突觸/神經元、fan-in/out、footprint、有效 AC、訓練成本。
- import 誰（repo 內）：（無）
- 被誰 import：（無）

（沒有頂層類別或函式）

### `src/bi3/eda/__init__.py`

- 行數：1
- 模組說明：EDA 流程：ABC 合成到 LUT、Vivado 報告解析。
- import 誰（repo 內）：（無）
- 被誰 import：（無）

（沒有頂層類別或函式）

### `src/bi3/model/__init__.py`

- 行數：1
- 模組說明：模型格式與匯出：矩陣式權重加上 BLIF/Verilog/NIR。
- import 誰（repo 內）：（無）
- 被誰 import：（無）

（沒有頂層類別或函式）

### `src/bi3/report/__init__.py`

- 行數：1
- 模組說明：統一成本表與報告產出。
- import 誰（repo 內）：（無）
- 被誰 import：（無）

（沒有頂層類別或函式）

### `src/bi3/stats/__init__.py`

- 行數：1
- 模組說明：統計與判準：Holm、配對 t、非劣檢定、bootstrap、Pareto。
- import 誰（repo 內）：（無）
- 被誰 import：（無）

（沒有頂層類別或函式）

### `src/bi3/tasks/__init__.py`

- 行數：1
- 模組說明：布林任務定義與評估：真值表、4×4 乘法器、IWLS 2020。
- import 誰（repo 內）：（無）
- 被誰 import：（無）

（沒有頂層類別或函式）

### `tests/conftest.py`

- 行數：46
- 模組說明：Shared pytest fixtures.
- import 誰（repo 內）：（無）
- 被誰 import：（無）

| 符號 | 種類 | 行 | 簽名 | 說明 |
|---|---|---:|---|---|
| `workdir` | function | 32 | (request) | A fresh, empty, writable directory named after the test, inside the repo. |

### `tests/test_build_codemap.py`

- 行數：348
- 模組說明：Tests for tools/build_codemap.py against a small fake project built in the repo's scratch dir.
- import 誰（repo 內）：（無）
- 被誰 import：（無）

| 符號 | 種類 | 行 | 簽名 | 說明 |
|---|---|---:|---|---|
| `load_tool` | function | 10 | () | Load tools/build_codemap.py by path, without touching sys.path. |
| `line_of` | function | 68 | (text, needle) | 1-based line number of the line that starts with needle. |
| `make_project` | function | 76 | (root) | Write the fake project and return its root. |
| `write_py` | function | 90 | (path, text) | Write a Python source file with LF newlines. |
| `infos_for` | function | 97 | (root) | Analyse the fake project and return {path: info}. |
| `run` | function | 104 | (root, *extra) | Call the tool's main() with --root. |
| `project` | function | 110 | (workdir) | The fake project, built in the repo's writable scratch dir (see conftest). |
| `test_functions_and_line_numbers` | function | 118 | (project) | （無說明） |
| `test_class_and_methods_listed_with_lines` | function | 128 | (project) | （無說明） |
| `test_signatures` | function | 139 | (project) | （無說明） |
| `test_docstring_first_line_and_missing` | function | 149 | (project) | （無說明） |
| `test_line_count` | function | 157 | (project) | （無說明） |
| `test_internal_imports_resolved_to_paths` | function | 165 | (project) | （無說明） |
| `test_stdlib_imports_are_not_listed` | function | 172 | (project) | （無說明） |
| `test_reverse_index` | function | 177 | (project) | （無說明） |
| `test_relative_import_resolves` | function | 186 | (project) | （無說明） |
| `test_from_import_with_several_names_records_every_submodule` | function | 193 | (project) | （無說明） |
| `test_relative_import_two_levels_up` | function | 203 | (project) | （無說明） |
| `test_from_import_of_a_plain_name_falls_back_to_the_package` | function | 210 | (project) | （無說明） |
| `test_import_as_alias_is_resolved` | function | 216 | (project) | （無說明） |
| `test_bom_file_is_parsed_and_warned` | function | 225 | (project) | （無說明） |
| `test_large_file_warning` | function | 236 | (project) | （無說明） |
| `test_undocumented_public_function_count` | function | 247 | (project) | （無說明） |
| `test_excluded_dirs_are_not_scanned` | function | 255 | (project) | （無說明） |
| `test_output_starts_with_the_generated_at_notice` | function | 269 | (project) | （無說明） |
| `test_check_passes_when_fresh` | function | 276 | (project, capsys) | （無說明） |
| `test_check_detects_missing_output` | function | 283 | (project, capsys) | （無說明） |
| `test_check_detects_stale_output` | function | 288 | (project, capsys) | （無說明） |
| `test_check_detects_sys_path_insert` | function | 298 | (project, capsys) | （無說明） |
| `test_check_detects_v2_import` | function | 310 | (project, capsys) | （無說明） |
| `test_violations_are_in_the_warnings_section` | function | 322 | (project) | （無說明） |
| `test_render_is_deterministic` | function | 333 | (project) | （無說明） |
| `test_written_file_is_byte_identical_across_runs` | function | 341 | (project) | （無說明） |

### `tests/test_smoke.py`

- 行數：28
- 模組說明：Smoke test: bi3 and every subpackage import, and each one is documented.
- import 誰（repo 內）：`src/bi3/__init__.py`
- 被誰 import：（無）

| 符號 | 種類 | 行 | 簽名 | 說明 |
|---|---|---:|---|---|
| `test_import_bi3` | function | 11 | () | The package itself imports. |
| `test_import_subpackage` | function | 18 | (name) | Every subpackage imports and carries a docstring. |
| `test_expected_subpackages_exist` | function | 24 | () | bi3.__all__ lists exactly the intended subpackages. |

### `tools/build_codemap.py`

- 行數：477
- 模組說明：Build docs/CODEMAP.md: where every function lives, what it does, and who uses it.
- import 誰（repo 內）：（無）
- 被誰 import：（無）

| 符號 | 種類 | 行 | 簽名 | 說明 |
|---|---|---:|---|---|
| `iter_py_files` | function | 32 | (root) | Every .py under the scanned dirs, as root-relative paths, sorted. |
| `module_names` | function | 47 | (rel) | Dotted names this file can be imported as (src/ layout plus top-level script). |
| `first_line` | function | 69 | (doc) | First line of a docstring, or None if there is none. |
| `signature` | function | 77 | (node) | Reconstruct the parameter signature, e.g. (a, b=1, *args, c, **kw). |
| `symbols_of` | function | 108 | (tree) | Top-level classes and functions, plus each class's methods. |
| `imports_of` | function | 131 | (tree) | Every import statement, with its line, as written. |
| `is_sys_path_insert` | function | 147 | (node) | Match the exact sys.path.insert(...) call shape. |
| `is_v2_import` | function | 159 | (node) | True if this import node pulls in v2_import (a hard-rule violation). |
| `build_index` | function | 171 | (files) | Dotted module name -> file. First file wins, in sorted order (deterministic). |
| `resolve` | function | 180 | (name, index) | Resolve an absolute module name, allowing truncation to a parent package. |
| `ascend` | function | 194 | (package, level) | Base package for a relative import: drop (level - 1) trailing components. |
| `resolve_from` | function | 203 | (base, aliases, index) | Resolve every target of a `from base import a, b` import. |
| `analyse` | function | 225 | (root, files, index) | Read and parse one file's worth of facts: symbols, imports, violations. |
| `reverse_index` | function | 286 | (infos) | Map each file to the sorted list of files that import it. |
| `undoc_public` | function | 296 | (info) | Count public functions and methods that have no docstring. |
| `_cell` | function | 307 | (text) | Make a value safe inside a Markdown table cell. |
| `_none` | function | 312 | (items) | Render an empty list of findings as （無）. |
| `render` | function | 317 | (root, infos=None) | Render the whole CODEMAP.md document as a string. |
| `main` | function | 425 | (argv=None) | Command-line entry point; returns the process exit code. |

### `tools/lint_notes.py`

- 行數：135
- 模組說明：Check note frontmatter against templates/NOTE_RULES.md.
- import 誰（repo 內）：（無）
- 被誰 import：（無）

| 符號 | 種類 | 行 | 簽名 | 說明 |
|---|---|---:|---|---|
| `skipped` | function | 26 | (rel) | （無說明） |
| `parse_frontmatter` | function | 30 | (text) | Return (fields, body) or (None, text). Handles key: value, [..] lists, \| blocks. |
| `Resolver` | class | 51 |  | Resolve [[target]] the way Obsidian does: by path suffix, else by file name. |
| 　└ `__init__` | method | 54 | (self, root) | （無說明） |
| 　└ `find` | method | 58 | (self, target) | （無說明） |
| `main` | function | 72 | (argv) | （無說明） |
