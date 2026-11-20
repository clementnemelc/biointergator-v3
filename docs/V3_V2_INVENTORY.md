---
type: 索引
purpose: v2 的哪些資源可以帶到 v3、怎麼帶？哪些只當參考、哪些封存或可刪？
summary: v2 全 repo 1,546 檔（盤點子集 895 檔）中，v3 可帶入的原樣資源（A）12 項、改寫資源（B）22 個程式；A 類在乾淨行程中載入 0 個 biointegrator 模組，B 類載入 5–39 個（threshold_limit 鏈 39/60）。引擎測試 270 passed／2 skipped，viewer 測試 18 passed／1 failed（bundle stale）。`.tmp` 221 項中只有 1 項被報告引用，其餘列刪除候選。
status: active
date: 2026-11-20
produced_by: []
cites:
  - "[[V3_OVERVIEW]]"
  - "[[NLB_DRIFT_LOCAL_READOUT]]"
  - "[[NOTEBOOK]]"
---

# v2 → v3 資源盤點

> 依 `.tmp/tasks/v3_inventory.md` 執行（2026-11-20）。v2 一律不修，只盤點；本檔是唯一新增的輸出（＋機器可讀的 `.csv`）。

**盤點範圍**：repo 全樹 1,546 檔中的 895 檔（其餘 651 檔是 `.tmp/`、`Claude outputs/`、`__pycache__`、`.git` 等）；A/B/C/D/E 五類見 §2。

## 1. 一句話結論

**v3 不需要 v2 的引擎，但需要它的「資料層、建構式演算法、成本/統計工具」與一批可引用的數字。** 可原樣帶入 12 項（A）、需解耦後帶入 22 個程式（B）；真正的空白是 EDA/FPGA 側（ABC、Vivado、LUT 成本）與矩陣式模型格式，v2 完全沒有。

| 類別 | 項數 | 說明 |
|---|---:|---|
| A 原樣帶入 | 12 | 9 個程式（MC_Maze 讀取、RCG 純網表、lint）＋規範/資料 3 項 |
| B 改寫帶入 | 22 | 四個子系統：模型格式與成本、建構式演算法、統計與判準、Stringer/梯度對照 |
| C 只作參考 | 26 組 | 設計、判準與可引用數字（含 HUEBER、DECK_PROVENANCE、各研究報告）|
| D 封存 | 11 組 | 引擎本體、viewer、外掛、vendor、v3 範圍外的研究 |
| E 刪除候選 | 10 組 | `.tmp` 221 項、`Claude outputs` 447 檔、`results` 258 檔、重複副本與簡報產物 |

## 2. 總表

### 2.1 A 類（原樣帶入，12 項）

| 路徑 | 類別 | v3 用途 | 依賴 | 測試狀態 | 工作量 | 備註 |
|---|---|---|---|---|---|---|
| experiments/nlb_regression/preflight/common.py | A | MC_Maze 讀取、10ms bin、lag 特徵、ridge、熱度計編碼、cube/cover 工具 | 0 個 biointegrator 模組（只 h5py/numpy） | 無測試（腳本）；import 成功 | S | v3 資料層首選；`load_session`/`build_features`/`ridge`/`therm_edges`/`encode_therm`/`bits_to_int` |
| experiments/nlb_regression/preflight/search_encoder.py | A | encoder 搜尋（7 種特徵建構器 × 42 組 K,L） | 0 個（只 common） | 無測試；import 成功 | S | `causal_smooth`/`fit_thresholds`/`pls2`/`rmse`/`encode_with` |
| experiments/nlb/nlb_mc_maze_ridge.py | A | MC_Maze ridge 解碼＋int8 量化 | 0 個（h5py/numpy） | 無測試；import 成功 | S | R²≈0.18 的預檢數字來源 |
| experiments/nlb/nlb_mc_maze_rcg.py | A | 8-bit 量化 ridge 的 RCG Boolean surrogate | 0 個（numpy/scipy） | 無測試；import 成功 | S | 142 gates/765 synapses/depth3 |
| experiments/nlb/nlb_flip_budget.py | A | 誤差→決策翻轉率（解析＋蒙地卡羅） | 0 個（numpy） | 無測試；import 成功 | S | 全部是推算，不是量測 |
| experiments/rcg/rcg_alu8_netlist.py | A | 8-bit bit-sliced 網表 depth13（350 gates/968 syn） | 0 個（json/sys/time） | 無測試；內建 524,288 列驗證 | M | 純資料建構，可直接搬 |
| experiments/rcg/rcg_alu8_netlist_depth8_tree.py | A | depth-8 + tree OR 變體（441/1,419/d9） | 0 個 | 無測試 | S | fan-in 15→9 的取捨版本 |
| experiments/rcg/rcg_alu8_lp_merge_probe.py | A | 4-bit comparator 的 LP merge probe | 0 個（numpy/scipy） | 無測試 | S | 投影 395 gates/1,229 syn，未重驗 |
| tools/lint_notes.py | A | 筆記 frontmatter lint | 0 個（stdlib） | 無測試；本輪實際用它驗證 111 份 | S | v3 文件規範可沿用 |
| templates/NOTE_RULES.md + templates/note.md | A | 筆記 frontmatter 規則與範本 | — | lint 適用 | S | 純文件 |
| docs/NLB_DRIFT_LOCAL_READOUT.md | A | 事前登記規格：局部讀出對抗漂移（H0/H1/H2＋停損） | — | — | S | 可改寫成 v3 先導協定；實驗從未執行 |
| experiments/nlb_regression/data/mc_maze_small_train.nwb | A | MC_Maze small（142 units/100 trials/10ms） | — | — | S | 唯一本地資料；29.2 MB；v3 需完整 NLB 資料 |

### 2.2 B 類（改寫帶入，22 項）

| 路徑 | 類別 | v3 用途 | 依賴（乾淨行程載入） | 測試狀態 | 工作量 | 備註 |
|---|---|---|---|---|---|---|
| biointegrator/io/schema.py | B | 模型 JSON schema（逐神經元＋逐邊，非矩陣） | import 後載入 10 個 bio 模組 | test_io_viz（270 passed 之一） | M | `EdgeRecord{source,target,weight,delay,...}`；v3 需加矩陣／NIR |
| biointegrator/io/export.py | B | 寫檔＋CLI（`biointegrator-export`） | 11 個 bio 模組 | test_io_viz | S | 依 schema 改 |
| biointegrator/cost/estimator.py | B | 資源指標（neurons/synapses/fan-in-out/critical path/spikes/energy proxy） | 16 個 bio 模組 | test_cost | M | `estimate_graph(graph)` 較易解耦；LUT 欄位不存在 |
| biointegrator/cost/mapping.py | B | ChipSpec 映射可行性（容量/延遲 sanity check） | 16 個 bio 模組 | test_cost | L | 對象是 neuromorphic core，不是 FPGA；v3 需重寫 |
| biointegrator/structure/graph.py | B | DiGraph＋topological_sort＋critical_path（538 行） | 5 個 bio 模組 | test_structure/test_cost | S | `DiGraph` 本身幾乎獨立，`digraph_from_network` 綁 Network |
| biointegrator/bench/tasks.py | B | 布林任務、真值表、readout（1,045 行） | 31 個 bio 模組 | test_bench | M | v3 的 4×4／IWLS 任務可抽真值表與評估 |
| biointegrator/plasticity/readout.py | B | LocalReadoutHead/LocalReadoutRule（分類頭） | 14 個 bio 模組 | test_plasticity | M | 不能直接做回歸；NLB 規格已預期 |
| biointegrator/growth/residual.py | B | 殘差＋發火生長政策（cascade correlation 形式） | 21 個 bio 模組 | test_growth | M | H4/H5 的可比較實作 |
| experiments/rcg/rcg_mult4.py | B | 4×4 multiplier：maximal cubes＋greedy cover＋MILP | 34 個 bio 模組（用 Network 驗證/匯出） | 無測試 | M | `G`/`PATTERNS`/`TASK`/`maximal_cubes`/`greedy_cover`/`milp_cover`/`evaluate` |
| experiments/rcg/rcg_alu4.py（＋decomposed／lp_merge） | B | 4-bit ALU：flat/decomposed/LP merge（40 gates/257 syn 最佳） | 34 個 bio 模組 | 無測試 | M | `cube_gate`/`maximal_cubes`/`greedy_cover`/`milp_cover`/`evaluate` |
| experiments/rcg/rcg_alu8_netlist_depth8.py | B | depth-8 canonical 網表（434/1,412/d8，524,288 列 0 錯） | 31 個 bio 模組（只為 build_network） | 無測試 | M | `N`/`ROWS`/`alu`/`build_network`/`main` |
| experiments/latency/targeted_mult4.py | B | 3-tick 4×4 特徵建構（Feature/MULTIPLIER/TARGETS） | 31 個 bio 模組 | 無測試 | M | 被 18 支腳本 import；`build_pool`/`solve`/`grow`/`prune`/`synapse_count` |
| experiments/latency/lp_prior_feasibility.py | B | 小 fan-in 先驗的 LP 可行性 | 31 個 bio 模組 | 無測試 | M | `build_network`/`lp_for_bit` |
| experiments/latency/quantize_prior.py | B | 固定精度 MILP 重解 | 31 個 bio 模組 | 無測試 | M | `milp_for_bit` |
| experiments/latency/optimize_bounded.py | B | L1 最小化 MILP | 31 個 bio 模組 | 無測試 | M | `l1_for_bit` |
| experiments/latency/prune_hybrid.py | B | grow vs prune 共同池比較 | 31 個 bio 模組 | 無測試 | M | `batch_prune`/`hybrid_pool` |
| experiments/threshold_limit/threshold_limit.py | B | 事實上的共用函式庫（1,497 行）：Stringer 解碼、編碼、成本、並行 | 39 個 bio 模組（整個套件） | 無測試 | L | 29 函式＋14 常數被 7 支腳本使用；與 Stringer 資料深度綁定 |
| experiments/threshold_limit/build_cost/build_cost.py | B | 建構/推論/位元成本 | 38 個 bio 模組 | 無測試 | M | `infer_ops`/`build_ops` |
| experiments/threshold_limit/pareto/pareto.py | B | 誤差 vs 突觸/位元 Pareto | 38 個 bio 模組 | 無測試 | S | `f2_infer_ops`/`frontier` |
| experiments/cnn_decoder/cnn_decoder.py | B | MLP/1D-CNN 梯度對照（torch） | 38 個 bio 模組 | 無測試 | M | v3 梯度 baseline 的前身 |
| experiments/stringer_constructive/stringer_constructive.py | B | C1/C2/C3 資料統計式結構初始化＋讀出 | 38 個 bio 模組 | 無測試 | L | 16 個函式被 constructive_advantage 使用；需 Stringer 原始資料 |
| experiments/constructive_advantage/constructive_advantage.py | B | 建構式上限/資源/退化分析＋統計（1,826 行） | 38 個 bio 模組 | 無測試 | L | holm/margin_test/non-inferiority/Paired t/成本表 |

### 2.3 C 類（只作參考，26 組）

| 路徑 | 類別 | 內容 | 依賴 | 測試狀態 | 工作量 | 備註 |
|---|---|---|---|---|---|---|
| docs/V3_OVERVIEW.md | C | v3 定義、五假說、判準 | — | 有 frontmatter（active） | — |  |
| docs/V3_WHY_CONSTRUCTIVE.md | C | 建構式 vs 梯度/EDA 的文獻檢核 | — | active | — |  |
| docs/V3_INIT_GROWTH_LITREVIEW.md | C | 初始化規則與生長準則文獻現況 | — | active | — |  |
| docs/NOTEBOOK.md | C | 量測與指令、V1 artifact 參數、負面結果 | — | active | — | 被引用最多的筆記（6 條） |
| docs/PROJECT_SUMMARY.md | C | 一頁摘要（272 tests 已過期） | — | active | — |  |
| docs/HANDOFF.md | C | 交接：H1–H5 與下一步 | — | active | — |  |
| docs/FOLDER_CONVENTIONS.md | C | 目錄規範（§4/§10 過期） | — | active | — |  |
| docs/ARCHITECTURE.md | C | 三層架構與 tick 語意 | — | active | — |  |
| docs/EXPERIMENTS_EXPLAINED.md | C | 對外說明五組實驗 | — | active | — |  |
| docs/MODEL_ROADMAP.md | C | R/Rb/C1/C3/NB→F2/F3 路線圖 | — | active | — |  |
| docs/PRIOR_ART_HYBRID_DECODER_LOGIC.md | C | 先例調查（Simplex/BCI 安全/電路驗證） | — | active | — |  |
| docs/RESEARCH_LOG.md | C | 收束文件（待重寫） | — | active | — |  |
| docs/RESEARCH_LOG_CLAIM_CHECK.md | C | Scite 逐條查證 | — | active | — |  |
| docs/root/THRESHOLD_NO_ADVANTAGE.md | C | 閾值網路無優勢的證據清單 | — | active | — | 2026-11-11 |
| docs/root/INTERVIEW_DATA_SUMMARY*.md（4 份） | C | 面試前補數據摘要（含 4.223×/1.369×、12.24° 等） | — | active | — | 數字出處 |
| docs/CONSTRUCTIVE_ADVANTAGE.md 等 6 份實驗規格 | C | 實驗設計與判定標準（現列任務單、無 frontmatter） | — | — | — | 規格原文已收錄在對應 README |
| experiments/nlb/HUEBER_2023_DECODER_BENCHMARK.md | C | Table 2：R² 0.2103–0.6515、SNN2 4.07ms/202 eff ops | — | active | — | v3 對外比較基準 |
| experiments/nlb/NLB_FLIP_BUDGET.md | C | 翻轉率推算（20.1%–34.8%） | — | active | — | 推算，非量測 |
| experiments/nlb/NLB_MC_MAZE_RIDGE_RCG.md | C | ridge→int8→RCG 的結果 | — | active | — |  |
| experiments/rcg/*.md（11 份報告） | C | RCG 各版本 gates/synapses/depth/驗證 | — | 10 份有 frontmatter（active/history） | — | Canonical：depth8 434/1,412 |
| experiments/latency/*.md（7 份） | C | T=3 精度線、量化、grow/prune 比較 | — | active/history | — |  |
| experiments/threshold_limit/README.md 等（5 份） | C | 閾值網路診斷五階段結果 | — | active | — |  |
| experiments/stringer_constructive/*.md（19 份） | C | C1/C2/C3 的負面結果 | — | active | — | Stringer 線已凍結 |
| experiments/nlb_regression/preflight/NLB_REGRESSION_PREFLIGHT_FINDINGS.md | C | 預檢發現：熱度計塌陷、pattern 只有 11–12 種 | — | active | — | v3 資料層必讀 |
| experiments/nlb_regression/AGENT_SPEC.md | C | 完整規格（未執行，preflight 推翻了假設） | — | 任務單（無 FM） | — |  |
| README.md / AGENTS.md / CLAUDE.md | C | 專案入口與 agent 規則 | — | active | — |  |

### 2.4 D 類（封存，11 組）

| 路徑 | 類別 | 內容 | 依賴 | 測試狀態 | 工作量 | 備註 |
|---|---|---|---|---|---|---|
| biointegrator/core/（7 檔） | D | tick 引擎（v3 不需要） | 彼此 + numpy | test_engine 等通過 | — |  |
| biointegrator/bench/{run,trainer,report,suites,experiment}.py | D | sweep/trainer/report 基礎設施 | 大量 | test_bench/test_configuration | — |  |
| biointegrator/baselines/{bptt,fixed_topology,handwired,base}.py | D | BPTT/固定拓撲/手寫電路 baseline | 大量 | test_bptt/test_regression_v1 | — | bptt 可當梯度 baseline 參考 |
| biointegrator/{plasticity/{three_factor,homeostasis,legacy},growth/{layerwise,prune,base}}.py | D | 三因子規則與其他生長政策 | 大量 | test_plasticity/test_growth | — | v2 研究主體，v3 不用 |
| biointegrator/viz/（4 檔）、serve.py | D | viewer 匯出與啟動 | — | test_io_viz/test_web_* | — |  |
| biointegrator/structure/{bounds,metrics}.py | D | 可判定下界與結構相似度；jaccard 全 0.5 | — | test_structure | — | 結構指標失效已知 |
| web/（50 檔） | D | viewer（含 engine.js/cost.js 移植） | — | 18 passed/1 failed（bundle stale） | — | v3 不用 |
| plugins/（16 檔） | D | DSH 外掛（script_refs/note-relations） | — | — | — | 工具鏈 |
| vendor/v1_models/（2 檔） | D | V1 驗證產物＝測試輸入 | — | test_regression_v1 | — | 不要刪 |
| experiments/{optical_readout,depth_decoding,photon_budget,optics_101,denoise_decoding} | D | 光學/深度/光子線（v3 範圍外） | matplotlib/numpy/torch | 無測試 | — |  |
| experiments/{local_digits,constructive_vs_pruning,distill,growth,spec_sweep,optimizer_vs_threefactor,discussion_followups,info_factorial,prior_fanout,init_vs_random,encoding_vs_training} | D | 其他研究線（報告為 C，程式 v3 不用） | 多為 numpy | 無測試 | — |  |

### 2.5 E 類（刪除候選，10 組；只列不刪）

| 路徑 | 類別 | 內容 | 依賴 | 測試狀態 | 工作量 | 備註 |
|---|---|---|---|---|---|---|
| .tmp/（213 檔）+ 根層 .tmp_*.py（8 檔） | E | 一次性腳本/渲染/探測；221 項中只有 1 項被報告引用（`.tmp/show_c1_samples.py`） | — | — | — | 可刪；例外見 §4 |
| Claude outputs/（447 檔 1.65 GB） | E | 簡報迭代（75 pptx＋407 png）；本輪 git 追蹤 0 檔 | — | — | — | 與 v3 無關；成本表 1 md+5 csv 為 C |
| results/（258 json） | E | 每次 run 的 per-seed 快取（gitignored、可重建） | — | — | — |  |
| _v2_smoke/（5 檔） | E | 中間產物 | — | — | — |  |
| DECK_PROVENANCE.md（根層） | E | 與 docs/ 版完全相同（MD5 db21e4526050） | — | — | — | 重複副本；本輪刪除被拒 |
| Claude outputs/RERUN.md | E | 與 experiments/info_factorial/RERUN.md 相同（MD5 da84923f92c1） | — | — | — | 重複副本 |
| INTERVIEW_DATA_TASKS_2/3.md、PPT_FUTURE.md、PPT_修改指示_3小时.md | E | 簡報/面試一次性指示 | — | — | — | 任務單 |
| docs/{DECK_INVENTORY,onepager_email_zh,onepager_provenance}.md | E | 簡報/對外文件，與 v3 無關 | — | — | — |  |
| experiments/depth_decoding 等研究內的一次性腳本 | E | 單次實驗腳本（結果與報告保留） | — | — | — |  |
| docs/RESEARCH_LOG.{docx,univer}、GROWTH_RULES_SLIDE.univer | E | Office/簡報產物（非筆記節點） | — | — | — |  |

### 2.6 結構問題（v2 不修，僅記錄）

| # | 問題 | 證據 |
|---|---|---|
| 1 | 42 個 `.py` 帶 UTF-8 BOM，`ast.parse` 需 `utf-8-sig` | 集中在 `experiments/rcg/`、`latency/`、`stringer_constructive/`、`distill/`、`nlb_regression/preflight/` |
| 2 | 71 支腳本靠 `sys.path.insert` 非正式 import（experiments 65 支） | 最大共用：`targeted_mult4.py`（18 支）、`threshold_limit.py`（7 支） |
| 3 | 4 層 `sys.path` 依賴鏈：`threshold_limit.py`→`constructive_advantage.py`→`stringer_constructive.py`→`constructive_vs_pruning.py`→`local_digits.py` | 任一環搬動就斷 |
| 4 | `.tmp/` 221 項中只有 1 項被報告引用 | `.tmp/show_c1_samples.py`（`docs/C1_SAMPLES.md` L6）；`DECK_PROVENANCE.md` 0 引用 |
| 5 | `Claude outputs/` 447 檔／1.65 GB 未被追蹤，也不在 `.gitignore` | `git ls-files`＝0；`git check-ignore` exit 1；`.git` 僅 11,021,890 bytes |
| 6 | ~~`optics_101.py` 編碼壞掉~~ → **誤判撤回** | `py_compile` exit 0；檔案是合法 UTF-8 且自帶 coding 宣告；原亂碼是 console GBK 顯示問題 |
| 7 | 文件與現況不符 | `AGENTS.md` 說「V2 全部未追蹤」但實際 433 檔被追蹤；`DECK_PROVENANCE.md` 根層與 `docs/` 完全相同（MD5 `db21e4526050`）；`info_factorial/README` 指向不存在的 `encoding_vs_training/README.md` |
| 8 | 完全沒有 EDA／FPGA 側程式 | 全 repo 搜 `LUT|vivado|yosys|blif|verilog` 只命中 `abc` 模組與變數名 |

## 3. v3 九項需求對照

| # | 需求 | v2 最接近的檔案 | 判定 |
|---|---|---|---|
| 1 | 模型匯出 JSON（矩陣權重） | `biointegrator/io/schema.py`＋`io/export.py` | **只能逐神經元／逐突觸**（`EdgeRecord{source,target,weight,delay,sign,plastic,frozen,learnable,origin}`），沒有矩陣欄位；`NodeRecord{depth,index}` 足以重建層間矩陣，但需自己寫轉換 |
| 2 | 成本計算 | `cost/estimator.py`、`mapping.py`、`budget.py` | `estimate_network(network)` 綁 `Network`；另有 `estimate_graph(graph)` 可從匯出檔重建。欄位有 neurons/synapses/fan-in-out/critical_path_ticks/spikes_per_inference/energy_proxy，**沒有 LUT／ms 延遲／有效 AC**；`ChipSpec` 是 neuromorphic core 不是 FPGA |
| 3 | 資料讀取（MC_Maze／Stringer／其他） | `preflight/common.py`（A）；`stringer_constructive.load_data`（B）；`nlb/*.py`（A） | MC_Maze 可直接帶；Stringer 資料在專案外（`target/斯科/`），只能帶讀取碼；**NeuroBench／FALCON／IWLS 2020 完全沒有** |
| 4 | 演算法（RCG／C1-C3／殘差生長／LocalReadout） | `rcg/rcg_mult4.py`、`rcg_lp_merge.py`、`rcg_alu4*.py`；`stringer_constructive.py`；`growth/residual.py`；`plasticity/readout.py` | RCG＝cubes＋greedy cover＋MILP/LP merge（完整）；C1/C2/C3＝資料統計式結構初始化（完整但綁 Stringer）；殘差＋發火完整；LocalReadout 是分類頭、**不能直接回歸** |
| 5 | 基線（ridge／Rb-q4／量化剪枝／encoder search） | `common.py`(ridge)、`constructive_advantage.rb_family`、`latency/quantize_*`、`prune_*`、`search_encoder.py` | 全部存在；**缺**決策樹/TreeLUT、Tsetlin、LAD、LogicNets、Brevitas |
| 6 | 統計與判定工具 | `constructive_advantage.py`：`holm`、`margin_test`（配對 t＋CI＋非劣 p）、`verdict_ceiling`、bootstrap 10,000；`cnn_decoder` 重用 | 有 Holm、配對 t、bootstrap CI、非劣檢定、Pareto；**分散在 experiment script，需抽成 `stats.py`** |
| 7 | 事前登記規格 | `docs/NLB_DRIFT_LOCAL_READOUT.md`（A）；`AGENT_SPEC.md`、各 `MINIMAL_EXPERIMENT.md`（C） | NLB 規格完整到「判定標準寫進 README 後不得修改」＋停損規則，可當 v3 協議模板 |
| 8 | 可引用參考數字 | `DECK_PROVENANCE.md`、`nlb/HUEBER_2023_DECODER_BENCHMARK.md`、`EXPERIMENTS_EXPLAINED.md`、`MODEL_ROADMAP.md`、`RESULTS_SYNTHESIS.md` | Hueber（R² 0.2103–0.6515、SNN2 4.07ms/202 eff ops）、Rb-q4（162 突觸/12.80°）、8-bit ALU（434 gates/1,412 syn/depth 8/524,288 列 0 錯）都有出處 |
| 9 | 測試 | `biointegrator/tests`（12 test＋1 smoke）、`web/tests`（4 pytest） | `io/schema`、`io/export`、`cost/*`、`structure/graph`、`bench/tasks`、`plasticity/readout`、`growth/*` 都有測試且通過；**`experiments/` 111 支腳本 0 測試** |

## 4. 重複版本與應以哪份為準

| 重複群 | 份數 | 差異 | 以哪份為準 |
|---|---:|---|---|
| `stringer_constructive` 的 `circ_err` | 24 | **完全相同**（hash `b472e1d1d0`） | 任一份；建議抽成 `stats.py` 一份 |
| `mae_of` | 14 | 完全相同（`fc9d73ca01`） | 同上 |
| `wiring_channels` | 19 | 完全相同（`3f597cd6ed`） | 同上 |
| `random_ids` | 20 | **2 個版本**：`stringer_constructive.py` 回傳 `permutation(n)[:k]`（未排序）；其餘 19 份回傳 `np.sort(...)` | 以 `stringer_constructive.py`（未排序）為母體；Copies 排序不影響集合、但影響欄位順序 → 移植時只留一份並明定是否排序 |
| RCG 8-bit 網表 | 3 版 | depth13＝350/968/d13；**depth8＝434/1,412/d8（canonical）**；tree＝441/1,419/d9 | `rcg_alu8_netlist_depth8.py`／`results/rcg_alu8_netlist_depth8.json` |
| `DECK_PROVENANCE.md` | 2 | 根層與 `docs/` 內容相同（MD5 `db21e4526050`） | `docs/DECK_PROVENANCE.md`（已加 frontmatter） |
| `RERUN.md` | 2 | `Claude outputs/` 與 `experiments/info_factorial/` 相同（MD5 `da84923f92c1`） | `experiments/info_factorial/RERUN.md` |
| `INTERVIEW_DATA_SUMMARY` 等 4 份 | 4 | 內容不同（不同批次） | 全部保留，非重複 |
| `討論記錄.md` vs `討論記錄-1.md` | 2 | 後者是前者的早期子集（564 vs 4,988 字元） | `討論記錄.md` |

## 5. 建議的 v3 起始骨架（文字提案）

```
v3/
├── data/        # common.py 的 load_session/build_features；新增 NeuroBench/FALCON/IWLS 讀取
├── tasks/       # bench/tasks.py 的真值表與評估；4×4、IWLS 2020
├── construct/   # rcg/（cubes+greedy_cover+milp_cover+lp_merge）、C1/C2 式統計初始化、殘差生長
├── baselines/   # ridge/Wiener、Rb-q4、TreeLUT、Tsetlin、LAD、LogicNets/Brevitas
├── model/       # 自訂 JSON（矩陣 W list）+ 權重陣列 + BLIF/Verilog + NIR 匯出
├── cost/        # LUT/延遲/突觸/神經元/fan-in-out/權重集合/footprint/AC；訓練成本
├── stats/       # holm、paired t、non-inferiority、bootstrap、Pareto（抽自 constructive_advantage）
├── eda/         # ABC → LUT、Vivado 報告解析（v2 完全沒有）
└── report/      # 統一成本表
```

介面建議：`Model{layers: list[int], W: list[np.ndarray], b: list[np.ndarray], delays?: list}`、`Cost{accuracy, luts, latency_ms, synapses, neurons, fan_in, fan_out, depth, weight_set, footprint, effective_acs, train_time, data_used}`、`Task.evaluate(model) -> metrics`。**先寫 `model/` 與 `cost/` 的格式，再搬演算法**——否則 v2 的逐邊格式會滲進來。

## 6. D／E 類清單與理由

D（封存，留在 v2）：`biointegrator/` 除 A/B 之外的模組（core、bench 執行層、baselines、其餘 plasticity/growth、viz）、`web/`、`plugins/`、`vendor/`、`serve.py`，以及 v3 範圍外的研究（optical_readout、depth_decoding、photon_budget、optics_101、denoise_decoding、local_digits、constructive_vs_pruning、distill、growth、spec_sweep、optimizer_vs_threefactor、discussion_followups、info_factorial、prior_fanout、init_vs_random、encoding_vs_training）。理由：v3 以 FPGA 為目標，不需要 tick 引擎；這些研究的程式與 v3 任務無關，但報告保留作 C。

E（刪除候選，只列不刪）：`.tmp/` 221 項（唯一被引用的是 `.tmp/show_c1_samples.py`）、`Claude outputs/` 440 項（排除成本表 1 md＋5 csv 與討論記錄後）、`results/` 258 檔、`_v2_smoke/` 5 檔、根層 `DECK_PROVENANCE.md` 與 `Claude outputs/RERUN.md` 兩個重複副本、`INTERVIEW_DATA_TASKS_*`／`PPT_*` 一次性指示、簡報/Office 產物。

## 7. 未解問題與「未驗證」項目

- **未驗證**：ABC／Vivado／LogicNets／Brevitas／NeuroBench／FALCON 的實際安裝與 API（repo 內完全沒有程式）。
- **未驗證**：v3 的 NIR 匯出需求；v2 沒有任何 NIR 實作。
- **未驗證**：MC_Maze 完整資料的下載與格式（只有 100 trials 的 small 子集在本地）。
- **未驗證**：Stringer 原始資料不在 repo（`target/斯科/`），本盤點無法確認其可用性。
- **未驗證**：把 `estimate_graph` 從 v2 `DiGraph` 解耦的成本（未實際改寫）。
- **已知不可主張**：v2 的 `structure_jaccard` 全為 0.5（無鑑別力）；4-bit 乘法器只有 5 seeds×30 epochs；翻轉率全部是推算。
- **資料層警告**：`nlb_regression` 預檢發現 4 個分位數門檻塌成 0.0（98.8% bin 是 0 次放電）、合法碼空間 625 但只出現 11–12 種 pattern、Variant B 有 42.4% label 衝突——v3 的二值化流程必須先處理這個，否則 RMSE 只會等於「預測平均值」。

## 8. 附錄：執行過的指令與輸出摘要

| 指令 | 輸出摘要 |
|---|---|
| `$py -m biointegrator.tests.smoke_engine_equivalence` | 全加器 8/8、半加器 4/4、case accuracy 1.000；「engine still reproduces V1」 |
| `$py -m pytest -p no:cacheprovider biointegrator/tests` | **270 passed, 2 skipped**（6.86s） |
| `$py -m pytest -p no:cacheprovider web/tests` | **18 passed, 1 skipped, 1 failed**：`test_web_bundle.py::test_bundle_is_not_stale`（bundle 內嵌的 `alu8_depth8.json` 與 `web/models/` 不一致 → 產生器說要重跑 `python -m biointegrator.viz.bundle`） |
| 乾淨行程 import 測試（22 支腳本＋8 個套件模組） | A 類 9 個程式全部載入 **0** 個 biointegrator 模組；B 類載入 31–38 個（`threshold_limit` 鏈 39／60） |
| 函式重複掃描（AST＋正規化 hash） | `circ_err` 24 份（1 版）、`mae_of` 14（1）、`wiring_channels` 19（1）、`random_ids` 20（2 版） |
| `git ls-files`／`.git` 大小 | 追蹤 **433** 檔；`Claude outputs` 追蹤 **0** 檔；`.git` **11,021,890 bytes**（129 檔） |
| `.tmp` 引用掃描（逐檔 basename＋全文） | `.tmp` 213 檔＋根層 8 檔＝**221** 項，只有 **1** 項被報告引用（`.tmp/show_c1_samples.py`） |
| `$py -m py_compile experiments/optics_101/optics_101.py` | exit 0（可編譯；先前懷疑的編碼問題是 console 顯示問題） |
| 讀 `experiments/rcg/results/*.json` | depth13 350/968/d13；depth8 434/1,412/d8；tree 441/1,419/d9；4-bit LP merge 40 gates/257 syn |

**寫檔方式**：本報告與 `.csv` 由 Python `open(..., 'w', encoding='utf-8', newline='')` 寫出（無 BOM；LF），未使用 PowerShell `Set-Content`／`Out-File`。

