---
type: 證據彙整
purpose: v3 要做什麼？為了解決什麼問題？這個問題成立嗎？成立的依據是什麼？（2026-11-21 改版：轉向邊緣閉環 BCI）
summary: |
  v3 是一份事前登記的比較研究，不是新工具：在邊緣閉環 BCI 的運動解碼上，以統一的成本表（準確度、FPGA 資源與延遲、功率推算、重新校準成本）比較線性、SNN、梯度與建構式解碼器。
  兩個主問題：簡單的量化線性解碼器加因果平滑，是否在相同準確度下和 SNN 一樣便宜；以及建構式初始化與局部更新，是否在少量資料的裝置上重新校準時佔優。布林任務降為方法驗證，Stringer 線凍結。
cites: ["[[V3_WHY_CONSTRUCTIVE]]", "[[V3_INIT_GROWTH_LITREVIEW]]", "[[NLB_DRIFT_LOCAL_READOUT]]"]
status: active
date: 2026-11-21
todo: NLB_DRIFT_LOCAL_READOUT 改寫成 v3 協議後，cites 改指新版本
---

# BioIntegrator v3：研究總覽

> **改版紀錄**
> - 2026-11-20：初版，以布林任務光譜為主要任務。
> - 2026-11-21：應用目標確定為**邊緣閉環 BCI**。BCI 解碼成為主要任務，布林任務降為方法驗證。之後寫正式協議時以協議為準。

## 1. 要做什麼

**一份事前登記的比較研究，不是開發新工具。** 用現成工具加上膠水程式和自己的演算法完成。

### 1.1 應用目標

植入式或頭戴式的閉環 BCI，在裝置端即時解碼運動意圖。這裡的硬體成本是硬約束，不是附加分數：植入裝置的功耗必須控制在大約 15–40 mW 以內，避免周圍腦組織過熱（BrainDistill，arXiv:2601.17625，轉引 Kim et al. 2007 等）。第一個硬體目標是 FPGA。

### 1.2 任務

| 角色 | 任務 | 用途 |
|---|---|---|
| **主要** | NeuroBench 猴子運動預測（primate reaching：兩隻恆河猴各 3 個 session，預測二維指尖速度） | 和既有 SNN／ANN／LSTM 文獻用同一套成本算法直接比較 |
| **主要** | FALCON（少量資料重新校準的基準，NeurIPS 2024） | 檢驗裝置漂移後的少量重新校準 |
| **先導** | MC_Maze small（本地已有，`data/raw/`） | 管線打通；人工漂移的先導實驗（`NLB_DRIFT_LOCAL_READOUT`） |
| 方法驗證 | 4×4 乘法器、IWLS 2020 | 確認建構式演算法本身正確，並和 ABC 比 LUT |
| 凍結 | Stringer 2021 | 保留為負面結果，不再投入 |

### 1.3 比較的解碼器

- **線性**：ridge／Wiener 加因果平滑；量化線性（int8、4-bit）；Kalman 濾波器
- **SNN**：NeuroBench 的基線與文獻上的串流式 SNN
- **梯度**：MLP、LSTM，含量化與剪枝
- **建構式**：資料統計式結構初始化（C1／C2 類）、殘差＋發火生長、局部讀出規則更新
- **EDA**（只在方法驗證任務）：ABC 合成後做 LUT 映射

### 1.4 成本表

| 層 | 欄位 | 用途 |
|---|---|---|
| 主要終點 | 準確度（R²）、LUT 數、閉環延遲（ms） | 判定勝負 |
| 解釋性指標 | 突觸數、神經元數、fan-in／fan-out、深度、權重集合與分佈、footprint、有效運算數（NeuroBench effective ACs／MACs） | 說明成本從哪裡來 |
| 訓練與重新校準 | 建構／訓練時間（含調參）、重新校準用的資料量、每次更新改動的突觸數與運算數 | BCI 的裝置上更新成本 |
| 功率 | 依運算數推算，或 FPGA 量測 | 推算值只標「推算」，不當主張 |

**運算數的算法要和 Hueber et al. 2023 的表一致**（同一套 MAC／有效運算／記憶體存取假設），否則不能和既有的 SNN 數字比較。

## 2. 為了解決什麼問題

### 2.1 主問題

**B1：簡單的線性解碼器是否被低估了？**

> 在 NeuroBench 猴子運動預測上，量化線性解碼器加因果平滑，能否在不明顯輸給 SNN 的準確度下，達到同量級或更低的有效運算數、footprint 與延遲？

由來：BCI 神經型態解碼最常被引用的成本基準（Hueber et al. 2023，v2 轉錄：`experiments/nlb/HUEBER_2023_DECODER_BENCHMARK.md`）比較了 UKF、rEFH、ANN、LSTM、SNN，**沒有一般的線性解碼器**。表上唯一的傳統方法 UKF 是非線性的 Kalman 變體，需要 28,799 個 MAC，於是「傳統方法比 SNN 貴上萬倍」容易被誤讀成「線性方法很貴」。

粗算（**推算**，不是量測）：96 通道、2 個輸出的線性解碼器，若輸入是脈衝，每個 4 ms bin 只需把有發火的通道對應的權重相加；以平均放電率約 20 Hz 估計，每個 bin 約 8 個通道發火、約 16 次加法；加上每個通道的因果平滑，每 bin 總共約一兩百次運算，和表上 SNN2 的 202 次有效運算同量級。**準確度能否接近 SNN2 的 R² 0.6292 是未知數**，這正是要量的。

**B2：建構式方法是否在重新校準時佔優？**

> 神經訊號漂移後，只用少量新資料在裝置上更新時，建構式初始化或局部讀出規則，能否以更少的資料和運算，回復和閉式重擬合或梯度微調同等的準確度？

由來：iBCI 的神經資料不穩定，使用者必須頻繁重新校準解碼器，而這需要重新收集資料（FALCON）。文獻顯示結構初始化只在少數條件下會保留優勢，其中之一就是**小資料**（見 [[V3_INIT_GROWTH_LITREVIEW]] 第 2 節）。裝置上重新校準正好是小資料加上運算受限。

### 2.2 方法層的假說（在布林驗證任務上）

沿用 2026-11-20 版的 H1–H5（細節見 [[V3_INIT_GROWTH_LITREVIEW]] 第 6 節）：覆蓋式結構的 LUT 數不多於 ABC（H1）、小樣本下結構初始化的優勢（H2）、雜訊下優勢消失（H3）、生長準則不輸隨機（H4）、深度成本（H5）。它們現在的角色是**確認演算法本身沒問題**，不是研究的主要結論。

## 3. 這個問題成立嗎？

| 子主張 | 判定 | 依據 |
|---|---|---|
| 邊緣 BCI 解碼的硬體成本是硬約束 | **成立** | 植入裝置的功耗限制（約 15–40 mW）來自組織溫升的安全上限 |
| 既有的 SNN 成本比較缺少簡單線性基線 | **成立（本次檢索範圍內未見系統比較）** | Hueber 表沒有 Wiener／ridge；「SNN 是否更省」的硬體研究比較的是 SNN 和同容量 ANN，不是線性模型 |
| 重新校準是 BCI 實用化的公認瓶頸 | **成立** | FALCON 就是為此建立的基準 |
| 建構式在重新校準（小資料）時可能佔優 | **有條件成立，待驗證** | 文獻支持「小資料下結構先驗較可能保留」；v2 在 Stringer（資料不算少、接近線性可讀）上的結構優勢只有 0.25°／0.04°，那個條件下沒有優勢 |
| 建構式的搜索領域在梯度與 EDA 之外 | **不成立** | 表達能力上都在梯度法的假設空間內；RCG 的步驟是閾值邏輯合成的既有技術（[[V3_WHY_CONSTRUCTIVE]]） |
| 需要開發新工具才能回答 | **不成立** | NeuroBench、FALCON、ABC、Vivado、LogicNets 都是現成的 |

**風險**：最可能的結果之一是「量化線性加平滑」再次成為支配解，和 v2 在 Stringer 上的結論一樣。這仍然有價值：它會修正目前文獻中 SNN 成本優勢的參照點；如果 SNN 勝出，也證明它的優勢經得起最強的簡單基線。

## 4. 依據清單

**v3 內的文獻整理**
- [[V3_WHY_CONSTRUCTIVE]]：建構式、梯度、EDA 的定位與先例
- [[V3_INIT_GROWTH_LITREVIEW]]：初始化規則與生長準則的研究現況
- [[NLB_DRIFT_LOCAL_READOUT]]：v2 寫好但未執行的重新校準先導規格（位於 `v2_import/docs/`）

**v2 的參考（純文字路徑，v2 已凍結在 tag `v2-final`）**
- v2：`experiments/nlb/HUEBER_2023_DECODER_BENCHMARK.md`：BCI 解碼器成本基準的逐列轉錄
- v2：`experiments/nlb_regression/preflight/NLB_REGRESSION_PREFLIGHT_FINDINGS.md`：MC_Maze 預檢。**警告**：二值化後 98.8% 的 bin 是 0 次放電，分位數門檻塌成 0；v3 的特徵流程必須先處理這件事
- v2：`THRESHOLD_NO_ADVANTAGE.md`、`experiments/stringer_constructive/` 各報告：Stringer 上的負面結果

**外部文獻**
- Hueber et al. 2023，*Benchmarking of hardware-efficient real-time neural decoding in brain–computer interfaces*，Neuromorphic Computing and Engineering
- Yik et al.，NeuroBench，arXiv:2304.04640
- Karpowicz et al. 2024，FALCON benchmark，NeurIPS Datasets and Benchmarks
- BrainDistill，arXiv:2601.17625（植入裝置功耗限制的轉引來源）

## 5. 下一步

1. **`src/bi3/model/` 與 `src/bi3/cost/`**（附測試）：矩陣式模型格式；成本計算要能重現 Hueber 表的算法（先拿表上一兩列做驗算）。
2. **取得資料**：NeuroBench primate reaching、FALCON，以及完整的 MC_Maze。來源與 SHA-256 記進 `data/DATA_README.md`。
3. **B1 的事前登記協議**：寫在 `docs/`，定好準確度的非劣界、成本的比較方式、解碼器清單，再跑任何實驗。
4. **把 `NLB_DRIFT_LOCAL_READOUT` 改寫成 v3 協議**（B2 的先導），先處理二值化塌縮的問題。
5. EDA／FPGA 環境（WSL＋ABC、Vivado）可以晚一點，等方法驗證任務開始時再裝。

## 6. 待決定

- FPGA 的目標型號
- SNN 解碼器的模擬方式：直接用 NeuroBench 的 snnTorch 基線，或另寫
- 套件名稱（暫定 `bi3`）
- `v2_import/` 要保留多久：v2 已有 tag，等需要的函式都重寫進 `src/bi3/` 後可以移除
