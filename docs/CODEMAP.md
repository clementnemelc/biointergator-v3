自動產生，請勿手動編輯；用 `python tools/build_codemap.py` 更新

# 程式碼地圖

掃描 `src`、`tests`、`tools`、`experiments`；排除 `v2_import/`、`.tmp/`、`data/`。共 30 個 `.py`、220 個類別／函式。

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
| `experiments/flyhash/grow.py` | 6 |
| `experiments/flyhash/report.py` | 5 |
| `experiments/flyhash/run_baseline.py` | 2 |
| `experiments/flyhash/supplement.py` | 1 |
| `experiments/flyhash/supplement3.py` | 7 |
| `experiments/flyhash/supplement4.py` | 6 |
| `experiments/olfaction/evalf.py` | 2 |
| `experiments/olfaction/f.py` | 3 |
| `experiments/olfaction/g2.py` | 3 |
| `experiments/olfaction/olf.py` | 4 |
| `experiments/olfaction/week1.py` | 3 |
| `experiments/olfaction/week2.py` | 4 |

### 無法用 `ast` 解析的檔案

（無）

## 全專案符號索引

| 符號 | 種類 | 位置 | 說明 |
|---|---|---|---|
| `sq_dists` | function | `experiments/flyhash/evaluate.py:14` | Squared Euclidean distances (\|Q\| x \|D\|); Q, D dense arrays or sparse matrices. |
| `_query_dists` | function | `experiments/flyhash/evaluate.py:26` | Distances from queries to the database D; database-row queries skip themselves. |
| `true_neighbors` | function | `experiments/flyhash/evaluate.py:36` | Indices of the frac*n nearest database points to each query (unordered). |
| `hash_ranking` | function | `experiments/flyhash/evaluate.py:47` | Top-R database indices per query in hash space, ties broken at random. |
| `mean_average_precision` | function | `experiments/flyhash/evaluate.py:62` | mAP of ranked predictions (q x R) against true-neighbour sets (q x R). |
| `precision_at_R` | function | `experiments/flyhash/evaluate.py:78` | Fraction of the top-R predictions that are true neighbours, averaged over queries. |
| `_relevance` | function | `experiments/flyhash/evaluate.py:83` | （無說明） |
| `self_check` | function | `experiments/flyhash/evaluate.py:87` | Perfect hash -> mAP 1; random or all-tied hash -> near-chance mAP (well under 1%). |
| `fly_activations` | function | `experiments/flyhash/flyhash.py:12` | Kenyon-cell activations X @ M.T with a sparse binary projection M (m x d). |
| `top_k_tags` | function | `experiments/flyhash/flyhash.py:22` | Winner-take-all: keep the k largest activations per row (APL inhibition). |
| `fly_hash` | function | `experiments/flyhash/flyhash.py:31` | FlyHash tag of length k from m Kenyon cells (sampling rate p). |
| `lsh_hash` | function | `experiments/flyhash/flyhash.py:36` | Classic LSH: dense i.i.d. Gaussian projection to k dims; sgn(Mx) if binary. |
| `load` | function | `experiments/flyhash/grow.py:53` | Raw database pixels (float64, integer-valued), their row sums, the mean-centred |
| `activations` | function | `experiments/flyhash/grow.py:61` | d * (X - mean) @ W.T, exact. |
| `cell_stats` | function | `experiments/flyhash/grow.py:66` | Per-cell (column) mean and max(std, 1e-8) of activations A (points x cells). |
| `topk_scratch` | function | `experiments/flyhash/grow.py:73` | Top-K cells per point, sorted by (-activation, cell index); stats = (mu, sd) normalises. |
| `insert_cell` | function | `experiments/flyhash/grow.py:85` | Top-K after adding cell j (larger than every existing index) with activations a. |
| `tags` | function | `experiments/flyhash/grow.py:98` | Binary tag matrix (n x M_A) with a one at each (row, cell). |
| `topk_tags` | function | `experiments/flyhash/grow.py:103` | （無說明） |
| `random_positive_tags` | function | `experiments/flyhash/grow.py:107` | Group F: per point, K random cells among those with activation > 0 (fewer if not enough). |
| `propose` | function | `experiments/flyhash/grow.py:120` | n candidate weight vectors in {-1, 0, +1}^d from one source (§4.3). |
| `error_pairs` | function | `experiments/flyhash/grow.py:149` | (query, point) pairs that are false negatives and false positives of the current hash. |
| `split_pool` | function | `experiments/flyhash/grow.py:156` | Split a fixed candidate total evenly over the sources; the remainder goes to random ones. |
| `r0_stream` | function | `experiments/flyhash/grow.py:163` | R0 cells and group A share this stream, so 'accept every R0 proposal' rebuilds group A. |
| `score` | function | `experiments/flyhash/grow.py:168` | （無說明） |
| `checkpoint` | function | `experiments/flyhash/grow.py:172` | （無說明） |
| `setup` | function | `experiments/flyhash/grow.py:189` | （無說明） |
| `r8_probs` | function | `experiments/flyhash/grow.py:197` | R8 sampling probability per pixel: proportional to its variance on the raw database. |
| `save_w` | function | `experiments/flyhash/grow.py:203` | （無說明） |
| `run_a` | function | `experiments/flyhash/grow.py:208` | Group A (R0 cells) or A8 (R8 cells): 7,840 cells at once; checkpoint m uses the first m. |
| `run_growth` | function | `experiments/flyhash/grow.py:223` | W0 (§7.9): start from these cells instead of M0 R0 cells. Then activations are always |
| `self_check` | function | `experiments/flyhash/grow.py:294` | §4.4: (1) incremental top-k == from scratch, ties included, raw and normalised; |
| `main` | function | `experiments/flyhash/grow.py:330` | （無說明） |
| `load_runs` | function | `experiments/flyhash/report.py:42` | （無說明） |
| `curves` | function | `experiments/flyhash/report.py:62` | group -> sorted list of (m, {metric: (mean, std, n)}). |
| `first_reach` | function | `experiments/flyhash/report.py:78` | First checkpoint (m, metrics) whose mean mAP >= thr, or None. |
| `seed_reach` | function | `experiments/flyhash/report.py:83` | Per seed, the first m with mAP >= that seed's own threshold (None if never). |
| `summarize` | function | `experiments/flyhash/report.py:92` | （無說明） |
| `table` | function | `experiments/flyhash/report.py:116` | （無說明） |
| `ext_table` | function | `experiments/flyhash/report.py:129` | mAP on database queries vs. queries from outside the database (MNIST test rows). |
| `plot` | function | `experiments/flyhash/report.py:141` | （無說明） |
| `main` | function | `experiments/flyhash/report.py:175` | （無說明） |
| `load_mnist` | function | `experiments/flyhash/run_baseline.py:26` | First 10,000 MNIST rows, each vector minus its own mean (README §2 point 1). |
| `run_trial` | function | `experiments/flyhash/run_baseline.py:32` | （無說明） |
| `main` | function | `experiments/flyhash/run_baseline.py:57` | （無說明） |
| `s2` | function | `experiments/flyhash/supplement.py:23` | R0 vs R8 cells, N_S2 each: activation scale, share of the top-K slots, edge synapses. |
| `s1` | function | `experiments/flyhash/supplement.py:42` | Top-K tags vs dense sign codes on the same M cells, database and outside queries. |
| `main` | function | `experiments/flyhash/supplement.py:64` | （無說明） |
| `three` | function | `experiments/flyhash/supplement3.py:30` | Scores of database codes H (and outside-query codes Hq) on the three query sets. |
| `sparse_and_dense` | function | `experiments/flyhash/supplement3.py:39` | Top-8 tags and (optionally) the 96-cell dense code (activation > own mean when norm). |
| `train_rows` | function | `experiments/flyhash/supplement3.py:56` | （無說明） |
| `kmeans_templates` | function | `experiments/flyhash/supplement3.py:61` | m MiniBatchKMeans centres, each sparsified to its FANIN largest \|values\| as +-1. |
| `sparsify` | function | `experiments/flyhash/supplement3.py:69` | Each row keeps its FANIN largest \|values\| as their sign (+-1); the rest are 0. |
| `itq` | function | `experiments/flyhash/supplement3.py:77` | ITQ (Gong & Lazebnik 2011): orthogonal R minimising \|\|sign(VR) - VR\|\|_F. Returns R, errors. |
| `itq_codes` | function | `experiments/flyhash/supplement3.py:91` | （無說明） |
| `check_itq` | function | `experiments/flyhash/supplement3.py:100` | （無說明） |
| `self_check` | function | `experiments/flyhash/supplement3.py:105` | （無說明） |
| `data_stage` | function | `experiments/flyhash/supplement3.py:117` | （無說明） |
| `grown_stage` | function | `experiments/flyhash/supplement3.py:144` | （無說明） |
| `main` | function | `experiments/flyhash/supplement3.py:160` | （無說明） |
| `competitive` | function | `experiments/flyhash/supplement4.py:31` | Winner-take-all competitive learning on unit vectors: only the template with the largest |
| `w_path` | function | `experiments/flyhash/supplement4.py:51` | （無說明） |
| `init_stage` | function | `experiments/flyhash/supplement4.py:55` | （無說明） |
| `grow_stage` | function | `experiments/flyhash/supplement4.py:71` | （無說明） |
| `summary_stage` | function | `experiments/flyhash/supplement4.py:84` | （無說明） |
| `self_check` | function | `experiments/flyhash/supplement4.py:108` | （無說明） |
| `main` | function | `experiments/flyhash/supplement4.py:117` | （無說明） |
| `eval_seed` | function | `experiments/olfaction/evalf.py:24` | （無說明） |
| `summary` | function | `experiments/olfaction/evalf.py:55` | （無說明） |
| `pr_from_kernel` | function | `experiments/olfaction/f.py:28` | Participation ratio from the (uncentred) Gram matrix H H^T of the samples. |
| `pr_direct` | function | `experiments/olfaction/f.py:36` | （無說明） |
| `candidates` | function | `experiments/olfaction/f.py:41` | 8 uniform random cells, 8 wired to the 6 largest inputs of a chosen training sample. |
| `grow` | function | `experiments/olfaction/f.py:54` | data = growth_data(kind, seed). F1 reads only data[0] (training inputs) — its labels are never touched. |
| `self_check` | function | `experiments/olfaction/f.py:93` | （無說明） |
| `main` | function | `experiments/olfaction/f.py:115` | （無說明） |
| `growth_data` | function | `experiments/olfaction/g2.py:30` | z-scored inputs and A-task labels for the readout-train (5 trials/odour) and scoring samples. |
| `cell_act` | function | `experiments/olfaction/g2.py:47` | Activation of cell(s) c (rows, 0/1 over 24 inputs), z-scored on the training samples. |
| `Base` | class | `experiments/olfaction/g2.py:54` | Active sets with k' = k_of(m + 1) over the current m cells, the k'-th value v and its |
| `__init__` | method | `experiments/olfaction/g2.py:58` | （無說明） |
| `kernel_with` | method | `experiments/olfaction/g2.py:72` | Kernel rows (all samples) x cols (train) after adding a cell with activations z. |
| `ridge_correct` | function | `experiments/olfaction/g2.py:86` | （無說明） |
| `run` | function | `experiments/olfaction/g2.py:91` | （無說明） |
| `self_check` | function | `experiments/olfaction/g2.py:136` | Incremental kernel == kernel rebuilt from scratch, for several m (k' == k and k' == k + 1). |
| `main` | function | `experiments/olfaction/g2.py:147` | （無說明） |
| `k_of` | function | `experiments/olfaction/olf.py:27` | Active cells per sample: 5 % of m, at least 1 (README §3.6); k_of(2000) == TOPK. |
| `top_k` | function | `experiments/olfaction/olf.py:32` | Binary mask of the k largest entries of each row. |
| `rng` | function | `experiments/olfaction/olf.py:39` | （無說明） |
| `build` | function | `experiments/olfaction/olf.py:44` | Pull the Hallem.2006.EN column out of the per-receptor DoOR files into one CSV. |
| `load` | function | `experiments/olfaction/olf.py:64` | -> R (110 x 24 change from spontaneous, spikes/s), sfr (24,), names, classes, receptors. |
| `trials` | function | `experiments/olfaction/olf.py:76` | (110, 40, 24) single-trial rates: Poisson(lambda T) / T, lambda = max(0, sfr + response). |
| `odour_split` | function | `experiments/olfaction/olf.py:82` | New-odour split: 60 % train, 20 % growth scoring, 20 % test (66 / 22 / 22). |
| `tasks` | function | `experiments/olfaction/olf.py:89` | (50, 110) bool odour labels for one task type. |
| `random_wiring` | function | `experiments/olfaction/olf.py:111` | (m, n_in) 0/1, each cell picks FANIN distinct inputs (uniform, or with probabilities p). |
| `core_mask` | function | `experiments/olfaction/olf.py:130` | （無說明） |
| `g3_probs` | function | `experiments/olfaction/olf.py:134` | Sampling probabilities: core receptors share weight w, the rest 1, with w set (bisection |
| `Expansion` | class | `experiments/olfaction/olf.py:153` | Inputs z-scored on the training samples, cells z-scored on the training samples, |
| `__init__` | method | `experiments/olfaction/olf.py:157` | （無說明） |
| `_act` | method | `experiments/olfaction/olf.py:163` | （無說明） |
| `__call__` | method | `experiments/olfaction/olf.py:166` | （無說明） |
| `Identity` | class | `experiments/olfaction/olf.py:170` | G0: receptors z-scored on the training samples, no expansion. |
| `__init__` | method | `experiments/olfaction/olf.py:173` | （無說明） |
| `__call__` | method | `experiments/olfaction/olf.py:176` | （無說明） |
| `delta_rule` | function | `experiments/olfaction/olf.py:180` | Normalised LMS: w += eta * (y - w.f) * f / \|f\|^2, targets +-1, bias input 1. |
| `predict` | function | `experiments/olfaction/olf.py:193` | （無說明） |
| `balanced_accuracy` | function | `experiments/olfaction/olf.py:197` | Per task (column): mean of hit rate and correct-rejection rate. |
| `samples` | function | `experiments/olfaction/olf.py:203` | Flatten (odour, trial) -> rows, and the odour index of each row. |
| `fit_eval` | function | `experiments/olfaction/olf.py:210` | Train one readout per task on n_train trials/odour of train_odours, return balanced |
| `self_check` | function | `experiments/olfaction/olf.py:220` | （無說明） |
| `setup` | function | `experiments/olfaction/week1.py:23` | （無說明） |
| `g1` | function | `experiments/olfaction/week1.py:29` | （無說明） |
| `grid_seed` | function | `experiments/olfaction/week1.py:33` | Validation balanced accuracy of G1 for every (eta, epochs), A tasks, 5 trials/odour. |
| `precheck_seed` | function | `experiments/olfaction/week1.py:50` | T2 separability on the training odours: fit trials 0-4, score trials 5-19, all 50 tasks. |
| `floor_seed` | function | `experiments/olfaction/week1.py:57` | Main evaluation (5 trials/odour) for G1 and a second G1 with other random wiring. |
| `main` | function | `experiments/olfaction/week1.py:73` | （無說明） |
| `g2_wiring` | function | `experiments/olfaction/week2.py:23` | （無說明） |
| `svm_eval` | function | `experiments/olfaction/week2.py:27` | （無說明） |
| `eval_seed` | function | `experiments/olfaction/week2.py:40` | （無說明） |
| `summary` | function | `experiments/olfaction/week2.py:72` | （無說明） |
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
| `test_test_files_are_not_counted_as_undocumented` | function | `tests/test_build_codemap.py:255` | （無說明） |
| `test_excluded_dirs_are_not_scanned` | function | `tests/test_build_codemap.py:263` | （無說明） |
| `test_output_starts_with_the_generated_at_notice` | function | `tests/test_build_codemap.py:277` | （無說明） |
| `test_check_passes_when_fresh` | function | `tests/test_build_codemap.py:284` | （無說明） |
| `test_check_detects_missing_output` | function | `tests/test_build_codemap.py:291` | （無說明） |
| `test_check_detects_stale_output` | function | `tests/test_build_codemap.py:296` | （無說明） |
| `test_check_detects_sys_path_insert` | function | `tests/test_build_codemap.py:306` | （無說明） |
| `test_check_detects_v2_import` | function | `tests/test_build_codemap.py:318` | （無說明） |
| `test_violations_are_in_the_warnings_section` | function | `tests/test_build_codemap.py:330` | （無說明） |
| `test_render_is_deterministic` | function | `tests/test_build_codemap.py:341` | （無說明） |
| `test_written_file_is_byte_identical_across_runs` | function | `tests/test_build_codemap.py:349` | （無說明） |
| `load` | function | `tests/test_build_note_index.py:11` | Load a module from tools/ by path and register it under its own name. |
| `write_note` | function | `tests/test_build_note_index.py:44` | Write one note with valid frontmatter. |
| `write_raw` | function | `tests/test_build_note_index.py:59` | Write a file verbatim. |
| `make_vault` | function | `tests/test_build_note_index.py:67` | a cites b, b cites c, d is produced by c, old is superseded, v2ref points into v2_import. |
| `parts` | function | `tests/test_build_note_index.py:82` | Collect notes and edges from the fake vault. |
| `run` | function | `tests/test_build_note_index.py:89` | Call the tool's main() with --root. |
| `project` | function | `tests/test_build_note_index.py:95` | The fake vault. |
| `test_notes_exclude_v2_import_and_generated_files` | function | `tests/test_build_note_index.py:103` | （無說明） |
| `test_file_without_frontmatter_is_not_a_node` | function | `tests/test_build_note_index.py:110` | （無說明） |
| `test_upstream_cites` | function | `tests/test_build_note_index.py:118` | （無說明） |
| `test_downstream_who_cites_it` | function | `tests/test_build_note_index.py:126` | （無說明） |
| `test_downstream_produced_by_is_reversed` | function | `tests/test_build_note_index.py:133` | （無說明） |
| `test_isolated_nodes` | function | `tests/test_build_note_index.py:140` | （無說明） |
| `test_note_linking_into_v2_import_is_not_isolated` | function | `tests/test_build_note_index.py:146` | （無說明） |
| `test_edge_into_v2_import_is_listed_as_external_reference` | function | `tests/test_build_note_index.py:155` | （無說明） |
| `test_external_reference_section_in_the_rendered_file` | function | `tests/test_build_note_index.py:163` | （無說明） |
| `test_ordinary_non_note_target_is_reported_separately` | function | `tests/test_build_note_index.py:172` | （無說明） |
| `test_broken_link_is_reported` | function | `tests/test_build_note_index.py:180` | （無說明） |
| `test_ambiguous_name_prefers_the_real_note_over_the_v2_copy` | function | `tests/test_build_note_index.py:189` | （無說明） |
| `test_grouped_by_type_in_canonical_order` | function | `tests/test_build_note_index.py:201` | （無說明） |
| `test_mermaid_contains_active_notes_and_their_edges` | function | `tests/test_build_note_index.py:207` | （無說明） |
| `test_mermaid_is_omitted_above_sixty_active_nodes` | function | `tests/test_build_note_index.py:217` | （無說明） |
| `test_header_line_and_no_frontmatter` | function | `tests/test_build_note_index.py:226` | （無說明） |
| `test_check_passes_when_fresh` | function | `tests/test_build_note_index.py:236` | （無說明） |
| `test_check_detects_missing_output` | function | `tests/test_build_note_index.py:243` | （無說明） |
| `test_check_detects_stale_output` | function | `tests/test_build_note_index.py:250` | （無說明） |
| `test_render_is_deterministic` | function | `tests/test_build_note_index.py:258` | （無說明） |
| `test_written_file_is_byte_identical_across_runs` | function | `tests/test_build_note_index.py:262` | （無說明） |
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
| `_cell` | function | `tools/build_codemap.py:313` | Make a value safe inside a Markdown table cell. |
| `_none` | function | `tools/build_codemap.py:325` | Render an empty list of findings as （無）. |
| `render` | function | `tools/build_codemap.py:330` | Render the whole CODEMAP.md document as a string. |
| `main` | function | `tools/build_codemap.py:438` | Command-line entry point; returns the process exit code. |
| `collect_notes` | function | `tools/build_note_index.py:45` | Every note that has frontmatter, keyed by repo-relative posix path. |
| `collect_edges` | function | `tools/build_note_index.py:59` | Sort every wikilink into note-to-note, external, and broken edges. |
| `build_maps` | function | `tools/build_note_index.py:84` | Upstream (what a note rests on) and downstream (what rests on it). |
| `isolated_nodes` | function | `tools/build_note_index.py:98` | Notes with no edge at all: nothing links to them and they link nowhere. |
| `_type_of` | function | `tools/build_note_index.py:117` | （無說明） |
| `_cell` | function | `tools/build_note_index.py:122` | Make a value safe inside a Markdown table cell. |
| `_links` | function | `tools/build_note_index.py:127` | （無說明） |
| `_label_map` | function | `tools/build_note_index.py:131` | A short, unique label per note: the file stem, or its path if ambiguous. |
| `mermaid` | function | `tools/build_note_index.py:145` | A Mermaid flow chart of the active notes, or a note saying why not. |
| `render` | function | `tools/build_note_index.py:164` | Render the whole NOTE_INDEX.md document as a string. |
| `main` | function | `tools/build_note_index.py:262` | Command-line entry point; returns the process exit code. |
| `skipped` | function | `tools/lint_notes.py:32` | True if this note is hidden, inside SKIP_DIRS, or a generated file. |
| `parse_frontmatter` | function | `tools/lint_notes.py:38` | Return (fields, body) or (None, text). Handles key: value, [..] lists, \| blocks. |
| `Resolver` | class | `tools/lint_notes.py:59` | Resolve a wikilink the way Obsidian does: by path suffix, else by file name. |
| `__init__` | method | `tools/lint_notes.py:62` | （無說明） |
| `find` | method | `tools/lint_notes.py:66` | Return the file paths this wikilink may mean (empty if broken). |
| `main` | function | `tools/lint_notes.py:89` | Lint the vault; returns the process exit code (1 if any ERROR). |

## 總覽

| 檔案 | 行數 | 說明 | 符號數 |
|---|---:|---|---:|
| `experiments/flyhash/evaluate.py` | 105 | Evaluation protocol of Dasgupta et al. 2017 (README §2). | 8 |
| `experiments/flyhash/flyhash.py` | 40 | FlyHash (Dasgupta et al. 2017) and the dense-Gaussian LSH it is compared with. | 4 |
| `experiments/flyhash/grow.py` | 352 | Day-2/3 constructive growth of the Kenyon-cell layer (README §4). | 21 |
| `experiments/flyhash/report.py` | 195 | Merge grow.py runs, build the README §7.4 table and the three §4.6 curves. | 9 |
| `experiments/flyhash/run_baseline.py` | 96 | Day-1 grid of README §3.3: FlyHash vs LSH on MNIST, mAP over 50 trials. | 3 |
| `experiments/flyhash/supplement.py` | 84 | Second supplement round, README §7.7: S2 (activation scale of R0 vs R8 cells) and | 3 |
| `experiments/flyhash/supplement3.py` | 173 | Third round, README §7.8: per-cell normalisation (N) and data-dependent controls (S4). | 12 |
| `experiments/flyhash/supplement4.py` | 135 | Fourth round, README §7.9: start from a statistical model (k-means templates), then grow. | 7 |
| `experiments/olfaction/evalf.py` | 114 | Follow-up F evaluation: every group at every checkpoint, every task type, 1 / 5 / 20 trials. | 2 |
| `experiments/olfaction/f.py` | 135 | Follow-up F (README §5): grow to fixed checkpoints with no stopping rule. | 6 |
| `experiments/olfaction/g2.py` | 165 | G2: grow the expansion layer one cell at a time on one task type's A tasks (README §2.7, §3.6). | 9 |
| `experiments/olfaction/olf.py` | 249 | Task predictability vs expansion-layer wiring (mushroom-body positive control), shared pieces. | 24 |
| `experiments/olfaction/week1.py` | 100 | Week 1 (README §2.4, §2.5, task sheet 流程 6): delta-rule hyperparameters on G1 training | 6 |
| `experiments/olfaction/week2.py` | 138 | Week 2: every group on every task type, 1 / 5 / 20 training trials per odour, and the | 4 |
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
| `tests/test_build_codemap.py` | 356 | Tests for tools/build_codemap.py against a small fake project built in the repo's scratch dir. | 34 |
| `tests/test_build_note_index.py` | 269 | Tests for tools/build_note_index.py against a small fake vault. | 28 |
| `tests/test_smoke.py` | 28 | Smoke test: bi3 and every subpackage import, and each one is documented. | 3 |
| `tools/build_codemap.py` | 490 | Build docs/CODEMAP.md: where every function lives, what it does, and who uses it. | 19 |
| `tools/build_note_index.py` | 295 | Build docs/NOTE_INDEX.md: the directed note graph, as text an agent can read. | 11 |
| `tools/lint_notes.py` | 153 | Check note frontmatter against templates/NOTE_RULES.md. | 6 |

## 檔案明細

### `experiments/flyhash/evaluate.py`

- 行數：105
- 模組說明：Evaluation protocol of Dasgupta et al. 2017 (README §2).
- import 誰（repo 內）：（無）
- 被誰 import：`experiments/flyhash/grow.py`、`experiments/flyhash/run_baseline.py`、`experiments/flyhash/supplement.py`、`experiments/flyhash/supplement3.py`

| 符號 | 種類 | 行 | 簽名 | 說明 |
|---|---|---:|---|---|
| `sq_dists` | function | 14 | (Q, D) | Squared Euclidean distances (\|Q\| x \|D\|); Q, D dense arrays or sparse matrices. |
| `_query_dists` | function | 26 | (D, queries) | Distances from queries to the database D; database-row queries skip themselves. |
| `true_neighbors` | function | 36 | (X, queries, frac=0.02) | Indices of the frac*n nearest database points to each query (unordered). |
| `hash_ranking` | function | 47 | (H, queries, R, seed, Hq=None) | Top-R database indices per query in hash space, ties broken at random. |
| `mean_average_precision` | function | 62 | (pred, truth, norm='R') | mAP of ranked predictions (q x R) against true-neighbour sets (q x R). |
| `precision_at_R` | function | 78 | (pred, truth) | Fraction of the top-R predictions that are true neighbours, averaged over queries. |
| `_relevance` | function | 83 | (pred, truth) | （無說明） |
| `self_check` | function | 87 | () | Perfect hash -> mAP 1; random or all-tied hash -> near-chance mAP (well under 1%). |

### `experiments/flyhash/flyhash.py`

- 行數：40
- 模組說明：FlyHash (Dasgupta et al. 2017) and the dense-Gaussian LSH it is compared with.
- import 誰（repo 內）：（無）
- 被誰 import：`experiments/flyhash/run_baseline.py`

| 符號 | 種類 | 行 | 簽名 | 說明 |
|---|---|---:|---|---|
| `fly_activations` | function | 12 | (X, m, p, seed) | Kenyon-cell activations X @ M.T with a sparse binary projection M (m x d). |
| `top_k_tags` | function | 22 | (A, k, binary=True) | Winner-take-all: keep the k largest activations per row (APL inhibition). |
| `fly_hash` | function | 31 | (X, m, p, k, seed, binary=True) | FlyHash tag of length k from m Kenyon cells (sampling rate p). |
| `lsh_hash` | function | 36 | (X, k, seed, binary=True) | Classic LSH: dense i.i.d. Gaussian projection to k dims; sgn(Mx) if binary. |

### `experiments/flyhash/grow.py`

- 行數：352
- 模組說明：Day-2/3 constructive growth of the Kenyon-cell layer (README §4).
- import 誰（repo 內）：`experiments/flyhash/evaluate.py`、`experiments/flyhash/run_baseline.py`
- 被誰 import：`experiments/flyhash/supplement.py`、`experiments/flyhash/supplement3.py`、`experiments/flyhash/supplement4.py`

| 符號 | 種類 | 行 | 簽名 | 說明 |
|---|---|---:|---|---|
| `load` | function | 53 | () | Raw database pixels (float64, integer-valued), their row sums, the mean-centred |
| `activations` | function | 61 | (Xraw, rowsum, W) | d * (X - mean) @ W.T, exact. |
| `cell_stats` | function | 66 | (A) | Per-cell (column) mean and max(std, 1e-8) of activations A (points x cells). |
| `topk_scratch` | function | 73 | (Xraw, rowsum, W, chunk=1000, stats=None) | Top-K cells per point, sorted by (-activation, cell index); stats = (mu, sd) normalises. |
| `insert_cell` | function | 85 | (idx, val, a, j) | Top-K after adding cell j (larger than every existing index) with activations a. |
| `tags` | function | 98 | (rows, cols, n) | Binary tag matrix (n x M_A) with a one at each (row, cell). |
| `topk_tags` | function | 103 | (idx) | （無說明） |
| `random_positive_tags` | function | 107 | (Xraw, rowsum, W, rng, chunk=1000) | Group F: per point, K random cells among those with activation > 0 (fewer if not enough). |
| `propose` | function | 120 | (source, n, rng, ctx) | n candidate weight vectors in {-1, 0, +1}^d from one source (§4.3). |
| `error_pairs` | function | 149 | (pred, truth, queries) | (query, point) pairs that are false negatives and false positives of the current hash. |
| `split_pool` | function | 156 | (total, sources, rng) | Split a fixed candidate total evenly over the sources; the remainder goes to random ones. |
| `r0_stream` | function | 163 | (seed) | R0 cells and group A share this stream, so 'accept every R0 proposal' rebuilds group A. |
| `score` | function | 168 | (pred, truth) | （無說明） |
| `checkpoint` | function | 172 | (m, W, idx, Xraw, rowsum, eq, e_truth, ext, seed, sources=None, f_rngs=None, stats=None) | （無說明） |
| `setup` | function | 189 | (seed, Xc, Xext) | （無說明） |
| `r8_probs` | function | 197 | (Xraw) | R8 sampling probability per pixel: proportional to its variance on the raw database. |
| `save_w` | function | 203 | (group, seed, W) | （無說明） |
| `run_a` | function | 208 | (group, seed, Xraw, rowsum, Xc, Xext, log=print) | Group A (R0 cells) or A8 (R8 cells): 7,840 cells at once; checkpoint m uses the first m. |
| `run_growth` | function | 223 | (group, seed, Xraw, rowsum, Xc, Xext, log=print, W0=None, pool_sources=None, checkpoints=CHECKPOINTS) | W0 (§7.9): start from these cells instead of M0 R0 cells. Then activations are always |
| `self_check` | function | 294 | (Xraw, rowsum, n=2000, m=256) | §4.4: (1) incremental top-k == from scratch, ties included, raw and normalised; |
| `main` | function | 330 | () | （無說明） |

### `experiments/flyhash/report.py`

- 行數：195
- 模組說明：Merge grow.py runs, build the README §7.4 table and the three §4.6 curves.
- import 誰（repo 內）：（無）
- 被誰 import：（無）

| 符號 | 種類 | 行 | 簽名 | 說明 |
|---|---|---:|---|---|
| `load_runs` | function | 42 | () | （無說明） |
| `curves` | function | 62 | (runs) | group -> sorted list of (m, {metric: (mean, std, n)}). |
| `first_reach` | function | 78 | (points, thr) | First checkpoint (m, metrics) whose mean mAP >= thr, or None. |
| `seed_reach` | function | 83 | (runs, g, thr_by_seed) | Per seed, the first m with mAP >= that seed's own threshold (None if never). |
| `summarize` | function | 92 | (runs, cv) | （無說明） |
| `table` | function | 116 | (summary) | （無說明） |
| `ext_table` | function | 129 | (cv) | mAP on database queries vs. queries from outside the database (MNIST test rows). |
| `plot` | function | 141 | (cv, summary, path) | （無說明） |
| `main` | function | 175 | () | （無說明） |

### `experiments/flyhash/run_baseline.py`

- 行數：96
- 模組說明：Day-1 grid of README §3.3: FlyHash vs LSH on MNIST, mAP over 50 trials.
- import 誰（repo 內）：`experiments/flyhash/evaluate.py`、`experiments/flyhash/flyhash.py`
- 被誰 import：`experiments/flyhash/grow.py`、`experiments/flyhash/supplement3.py`

| 符號 | 種類 | 行 | 簽名 | 說明 |
|---|---|---:|---|---|
| `load_mnist` | function | 26 | () | First 10,000 MNIST rows, each vector minus its own mean (README §2 point 1). |
| `run_trial` | function | 32 | (X, t) | （無說明） |
| `main` | function | 57 | () | （無說明） |

### `experiments/flyhash/supplement.py`

- 行數：84
- 模組說明：Second supplement round, README §7.7: S2 (activation scale of R0 vs R8 cells) and
- import 誰（repo 內）：`experiments/flyhash/evaluate.py`、`experiments/flyhash/grow.py`
- 被誰 import：（無）

| 符號 | 種類 | 行 | 簽名 | 說明 |
|---|---|---:|---|---|
| `s2` | function | 23 | (seed, Xraw, rowsum) | R0 vs R8 cells, N_S2 each: activation scale, share of the top-K slots, edge synapses. |
| `s1` | function | 42 | (group, seed, Xraw, rowsum, Xc, Xext) | Top-K tags vs dense sign codes on the same M cells, database and outside queries. |
| `main` | function | 64 | () | （無說明） |

### `experiments/flyhash/supplement3.py`

- 行數：173
- 模組說明：Third round, README §7.8: per-cell normalisation (N) and data-dependent controls (S4).
- import 誰（repo 內）：`experiments/flyhash/evaluate.py`、`experiments/flyhash/grow.py`、`experiments/flyhash/run_baseline.py`
- 被誰 import：`experiments/flyhash/supplement4.py`

| 符號 | 種類 | 行 | 簽名 | 說明 |
|---|---|---:|---|---|
| `three` | function | 30 | (seed, H, Hq, sets) | Scores of database codes H (and outside-query codes Hq) on the three query sets. |
| `sparse_and_dense` | function | 39 | (W, Xraw, rowsum, sets, seed, norm, dense=True) | Top-8 tags and (optionally) the 96-cell dense code (activation > own mean when norm). |
| `train_rows` | function | 56 | () | （無說明） |
| `kmeans_templates` | function | 61 | (Xtr, m, seed) | m MiniBatchKMeans centres, each sparsified to its FANIN largest \|values\| as +-1. |
| `sparsify` | function | 69 | (C) | Each row keeps its FANIN largest \|values\| as their sign (+-1); the rest are 0. |
| `itq` | function | 77 | (V, rng, iters=ITQ_ITERS) | ITQ (Gong & Lazebnik 2011): orthogonal R minimising \|\|sign(VR) - VR\|\|_F. Returns R, errors. |
| `itq_codes` | function | 91 | (Xtr, Xc, Xq_c, seed) | （無說明） |
| `check_itq` | function | 100 | (R, errs) | （無說明） |
| `self_check` | function | 105 | () | （無說明） |
| `data_stage` | function | 117 | (Xraw, rowsum, Xc, Xext) | （無說明） |
| `grown_stage` | function | 144 | (Xraw, rowsum, Xc, Xext) | （無說明） |
| `main` | function | 160 | () | （無說明） |

### `experiments/flyhash/supplement4.py`

- 行數：135
- 模組說明：Fourth round, README §7.9: start from a statistical model (k-means templates), then grow.
- import 誰（repo 內）：`experiments/flyhash/grow.py`、`experiments/flyhash/supplement3.py`
- 被誰 import：（無）

| 符號 | 種類 | 行 | 簽名 | 說明 |
|---|---|---:|---|---|
| `competitive` | function | 31 | (X, rng, m=M0, epochs=3, eta=(0.05, 0.001), check=1000) | Winner-take-all competitive learning on unit vectors: only the template with the largest |
| `w_path` | function | 51 | (kind, seed) | （無說明） |
| `init_stage` | function | 55 | (seed) | （無說明） |
| `grow_stage` | function | 71 | (group, seed) | （無說明） |
| `summary_stage` | function | 84 | () | （無說明） |
| `self_check` | function | 108 | () | （無說明） |
| `main` | function | 117 | () | （無說明） |

### `experiments/olfaction/evalf.py`

- 行數：114
- 模組說明：Follow-up F evaluation: every group at every checkpoint, every task type, 1 / 5 / 20 trials.
- import 誰（repo 內）：`experiments/olfaction/f.py`、`experiments/olfaction/olf.py`
- 被誰 import：（無）

| 符號 | 種類 | 行 | 簽名 | 說明 |
|---|---|---:|---|---|
| `eval_seed` | function | 24 | (seed, m_max) | （無說明） |
| `summary` | function | 55 | (m_max) | （無說明） |

### `experiments/olfaction/f.py`

- 行數：135
- 模組說明：Follow-up F (README §5): grow to fixed checkpoints with no stopping rule.
- import 誰（repo 內）：`experiments/olfaction/g2.py`、`experiments/olfaction/olf.py`
- 被誰 import：`experiments/olfaction/evalf.py`

| 符號 | 種類 | 行 | 簽名 | 說明 |
|---|---|---:|---|---|
| `pr_from_kernel` | function | 28 | (K) | Participation ratio from the (uncentred) Gram matrix H H^T of the samples. |
| `pr_direct` | function | 36 | (H) | （無說明） |
| `candidates` | function | 41 | (g, Za, err_rows) | 8 uniform random cells, 8 wired to the 6 largest inputs of a chosen training sample. |
| `grow` | function | 54 | (group, seed, data, m_max, log=print) | data = growth_data(kind, seed). F1 reads only data[0] (training inputs) — its labels are never touched. |
| `self_check` | function | 93 | () | （無說明） |
| `main` | function | 115 | () | （無說明） |

### `experiments/olfaction/g2.py`

- 行數：165
- 模組說明：G2: grow the expansion layer one cell at a time on one task type's A tasks (README §2.7, §3.6).
- import 誰（repo 內）：`experiments/olfaction/olf.py`
- 被誰 import：`experiments/olfaction/f.py`

| 符號 | 種類 | 行 | 簽名 | 說明 |
|---|---|---:|---|---|
| `growth_data` | function | 30 | (kind, seed) | z-scored inputs and A-task labels for the readout-train (5 trials/odour) and scoring samples. |
| `cell_act` | function | 47 | (Za, Zs, c) | Activation of cell(s) c (rows, 0/1 over 24 inputs), z-scored on the training samples. |
| `Base` | class | 54 |  | Active sets with k' = k_of(m + 1) over the current m cells, the k'-th value v and its |
| 　└ `__init__` | method | 58 | (self, Aa, As) | （無說明） |
| 　└ `kernel_with` | method | 72 | (self, z) | Kernel rows (all samples) x cols (train) after adding a cell with activations z. |
| `ridge_correct` | function | 86 | (K, n, T, Ys) | （無說明） |
| `run` | function | 91 | (kind, seed, log=print, m_max=M) | （無說明） |
| `self_check` | function | 136 | () | Incremental kernel == kernel rebuilt from scratch, for several m (k' == k and k' == k + 1). |
| `main` | function | 147 | () | （無說明） |

### `experiments/olfaction/olf.py`

- 行數：249
- 模組說明：Task predictability vs expansion-layer wiring (mushroom-body positive control), shared pieces.
- import 誰（repo 內）：（無）
- 被誰 import：`experiments/olfaction/evalf.py`、`experiments/olfaction/f.py`、`experiments/olfaction/g2.py`、`experiments/olfaction/week1.py`、`experiments/olfaction/week2.py`

| 符號 | 種類 | 行 | 簽名 | 說明 |
|---|---|---:|---|---|
| `k_of` | function | 27 | (m) | Active cells per sample: 5 % of m, at least 1 (README §3.6); k_of(2000) == TOPK. |
| `top_k` | function | 32 | (A, k) | Binary mask of the k largest entries of each row. |
| `rng` | function | 39 | (seed, purpose, *more) | （無說明） |
| `build` | function | 44 | () | Pull the Hallem.2006.EN column out of the per-receptor DoOR files into one CSV. |
| `load` | function | 64 | () | -> R (110 x 24 change from spontaneous, spikes/s), sfr (24,), names, classes, receptors. |
| `trials` | function | 76 | (R, sfr, seed) | (110, 40, 24) single-trial rates: Poisson(lambda T) / T, lambda = max(0, sfr + response). |
| `odour_split` | function | 82 | (seed, n=110) | New-odour split: 60 % train, 20 % growth scoring, 20 % test (66 / 22 / 22). |
| `tasks` | function | 89 | (kind, seed, R, classes) | (50, 110) bool odour labels for one task type. |
| `random_wiring` | function | 111 | (seed, purpose='wiring', m=M, n_in=24, p=None) | (m, n_in) 0/1, each cell picks FANIN distinct inputs (uniform, or with probabilities p). |
| `core_mask` | function | 130 | (receptors) | （無說明） |
| `g3_probs` | function | 134 | (receptors, n=20000) | Sampling probabilities: core receptors share weight w, the rest 1, with w set (bisection |
| `Expansion` | class | 153 |  | Inputs z-scored on the training samples, cells z-scored on the training samples, |
| 　└ `__init__` | method | 157 | (self, W, Xtrain) | （無說明） |
| 　└ `_act` | method | 163 | (self, X) | （無說明） |
| 　└ `__call__` | method | 166 | (self, X) | （無說明） |
| `Identity` | class | 170 |  | G0: receptors z-scored on the training samples, no expansion. |
| 　└ `__init__` | method | 173 | (self, Xtrain) | （無說明） |
| 　└ `__call__` | method | 176 | (self, X) | （無說明） |
| `delta_rule` | function | 180 | (F, Y, eta, epochs, g) | Normalised LMS: w += eta * (y - w.f) * f / \|f\|^2, targets +-1, bias input 1. |
| `predict` | function | 193 | (Wt, F) | （無說明） |
| `balanced_accuracy` | function | 197 | (P, Y) | Per task (column): mean of hit rate and correct-rejection rate. |
| `samples` | function | 203 | (Xtr, odours, trial_idx) | Flatten (odour, trial) -> rows, and the odour index of each row. |
| `fit_eval` | function | 210 | (make_layer, Xtr, Y, train_odours, n_train, test_odours, test_trials, eta, epochs, g) | Train one readout per task on n_train trials/odour of train_odours, return balanced |
| `self_check` | function | 220 | () | （無說明） |

### `experiments/olfaction/week1.py`

- 行數：100
- 模組說明：Week 1 (README §2.4, §2.5, task sheet 流程 6): delta-rule hyperparameters on G1 training
- import 誰（repo 內）：`experiments/olfaction/olf.py`
- 被誰 import：（無）

| 符號 | 種類 | 行 | 簽名 | 說明 |
|---|---|---:|---|---|
| `setup` | function | 23 | (seed) | （無說明） |
| `g1` | function | 29 | (W) | （無說明） |
| `grid_seed` | function | 33 | (seed) | Validation balanced accuracy of G1 for every (eta, epochs), A tasks, 5 trials/odour. |
| `precheck_seed` | function | 50 | (seed, eta, ep) | T2 separability on the training odours: fit trials 0-4, score trials 5-19, all 50 tasks. |
| `floor_seed` | function | 57 | (seed, eta, ep) | Main evaluation (5 trials/odour) for G1 and a second G1 with other random wiring. |
| `main` | function | 73 | () | （無說明） |

### `experiments/olfaction/week2.py`

- 行數：138
- 模組說明：Week 2: every group on every task type, 1 / 5 / 20 training trials per odour, and the
- import 誰（repo 內）：`experiments/olfaction/olf.py`
- 被誰 import：（無）

| 符號 | 種類 | 行 | 簽名 | 說明 |
|---|---|---:|---|---|
| `g2_wiring` | function | 23 | (kind, seed) | （無說明） |
| `svm_eval` | function | 27 | (Xt, Y, train_od, n, test_od, test_trials) | （無說明） |
| `eval_seed` | function | 40 | (seed) | （無說明） |
| `summary` | function | 72 | () | （無說明） |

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

- 行數：356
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
| `test_test_files_are_not_counted_as_undocumented` | function | 255 | (project) | （無說明） |
| `test_excluded_dirs_are_not_scanned` | function | 263 | (project) | （無說明） |
| `test_output_starts_with_the_generated_at_notice` | function | 277 | (project) | （無說明） |
| `test_check_passes_when_fresh` | function | 284 | (project, capsys) | （無說明） |
| `test_check_detects_missing_output` | function | 291 | (project, capsys) | （無說明） |
| `test_check_detects_stale_output` | function | 296 | (project, capsys) | （無說明） |
| `test_check_detects_sys_path_insert` | function | 306 | (project, capsys) | （無說明） |
| `test_check_detects_v2_import` | function | 318 | (project, capsys) | （無說明） |
| `test_violations_are_in_the_warnings_section` | function | 330 | (project) | （無說明） |
| `test_render_is_deterministic` | function | 341 | (project) | （無說明） |
| `test_written_file_is_byte_identical_across_runs` | function | 349 | (project) | （無說明） |

### `tests/test_build_note_index.py`

- 行數：269
- 模組說明：Tests for tools/build_note_index.py against a small fake vault.
- import 誰（repo 內）：（無）
- 被誰 import：（無）

| 符號 | 種類 | 行 | 簽名 | 說明 |
|---|---|---:|---|---|
| `load` | function | 11 | (name, path) | Load a module from tools/ by path and register it under its own name. |
| `write_note` | function | 44 | (root, rel, type='證據彙整', status='active', purpose='為什麼存在？', summary='結論。', cites=(), produced_by=()) | Write one note with valid frontmatter. |
| `write_raw` | function | 59 | (root, rel, text) | Write a file verbatim. |
| `make_vault` | function | 67 | (root) | a cites b, b cites c, d is produced by c, old is superseded, v2ref points into v2_import. |
| `parts` | function | 82 | (root) | Collect notes and edges from the fake vault. |
| `run` | function | 89 | (root, *extra) | Call the tool's main() with --root. |
| `project` | function | 95 | (workdir) | The fake vault. |
| `test_notes_exclude_v2_import_and_generated_files` | function | 103 | (project) | （無說明） |
| `test_file_without_frontmatter_is_not_a_node` | function | 110 | (project) | （無說明） |
| `test_upstream_cites` | function | 118 | (project) | （無說明） |
| `test_downstream_who_cites_it` | function | 126 | (project) | （無說明） |
| `test_downstream_produced_by_is_reversed` | function | 133 | (project) | （無說明） |
| `test_isolated_nodes` | function | 140 | (project) | （無說明） |
| `test_note_linking_into_v2_import_is_not_isolated` | function | 146 | (project) | （無說明） |
| `test_edge_into_v2_import_is_listed_as_external_reference` | function | 155 | (project) | （無說明） |
| `test_external_reference_section_in_the_rendered_file` | function | 163 | (project) | （無說明） |
| `test_ordinary_non_note_target_is_reported_separately` | function | 172 | (project) | （無說明） |
| `test_broken_link_is_reported` | function | 180 | (project) | （無說明） |
| `test_ambiguous_name_prefers_the_real_note_over_the_v2_copy` | function | 189 | (project) | （無說明） |
| `test_grouped_by_type_in_canonical_order` | function | 201 | (project) | （無說明） |
| `test_mermaid_contains_active_notes_and_their_edges` | function | 207 | (project) | （無說明） |
| `test_mermaid_is_omitted_above_sixty_active_nodes` | function | 217 | (workdir) | （無說明） |
| `test_header_line_and_no_frontmatter` | function | 226 | (project) | （無說明） |
| `test_check_passes_when_fresh` | function | 236 | (project, capsys) | （無說明） |
| `test_check_detects_missing_output` | function | 243 | (workdir, capsys) | （無說明） |
| `test_check_detects_stale_output` | function | 250 | (project, capsys) | （無說明） |
| `test_render_is_deterministic` | function | 258 | (project) | （無說明） |
| `test_written_file_is_byte_identical_across_runs` | function | 262 | (project) | （無說明） |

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

- 行數：490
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
| `_cell` | function | 313 | (text) | Make a value safe inside a Markdown table cell. |
| `_none` | function | 325 | (items) | Render an empty list of findings as （無）. |
| `render` | function | 330 | (root, infos=None) | Render the whole CODEMAP.md document as a string. |
| `main` | function | 438 | (argv=None) | Command-line entry point; returns the process exit code. |

### `tools/build_note_index.py`

- 行數：295
- 模組說明：Build docs/NOTE_INDEX.md: the directed note graph, as text an agent can read.
- import 誰（repo 內）：`tools/lint_notes.py`
- 被誰 import：（無）

| 符號 | 種類 | 行 | 簽名 | 說明 |
|---|---|---:|---|---|
| `collect_notes` | function | 45 | (root) | Every note that has frontmatter, keyed by repo-relative posix path. |
| `collect_edges` | function | 59 | (notes, resolver) | Sort every wikilink into note-to-note, external, and broken edges. |
| `build_maps` | function | 84 | (notes, internal) | Upstream (what a note rests on) and downstream (what rests on it). |
| `isolated_nodes` | function | 98 | (notes, internal, external=()) | Notes with no edge at all: nothing links to them and they link nowhere. |
| `_type_of` | function | 117 | (note) | （無說明） |
| `_cell` | function | 122 | (text) | Make a value safe inside a Markdown table cell. |
| `_links` | function | 127 | (paths) | （無說明） |
| `_label_map` | function | 131 | (notes, names) | A short, unique label per note: the file stem, or its path if ambiguous. |
| `mermaid` | function | 145 | (notes, internal) | A Mermaid flow chart of the active notes, or a note saying why not. |
| `render` | function | 164 | (root) | Render the whole NOTE_INDEX.md document as a string. |
| `main` | function | 262 | (argv=None) | Command-line entry point; returns the process exit code. |

### `tools/lint_notes.py`

- 行數：153
- 模組說明：Check note frontmatter against templates/NOTE_RULES.md.
- import 誰（repo 內）：（無）
- 被誰 import：`tools/build_note_index.py`

| 符號 | 種類 | 行 | 簽名 | 說明 |
|---|---|---:|---|---|
| `skipped` | function | 32 | (rel) | True if this note is hidden, inside SKIP_DIRS, or a generated file. |
| `parse_frontmatter` | function | 38 | (text) | Return (fields, body) or (None, text). Handles key: value, [..] lists, \| blocks. |
| `Resolver` | class | 59 |  | Resolve a wikilink the way Obsidian does: by path suffix, else by file name. |
| 　└ `__init__` | method | 62 | (self, root) | （無說明） |
| 　└ `find` | method | 66 | (self, target) | Return the file paths this wikilink may mean (empty if broken). |
| `main` | function | 89 | (argv) | Lint the vault; returns the process exit code (1 if any ERROR). |
