---
type: 證據彙整
purpose: 「建構式生長演算法的搜索領域不在梯度下降／EDA 範圍內」這個主張是否成立？作為 v3「為什麼開發」的根基
summary: |
  原句過強：表達能力上，任何整數權重閾值網路都在梯度法（BNN/QAT）的假設空間內；RCG 的立方覆蓋＋LP 合併也是閾值邏輯合成（LSAT、TELS）的既有技術。
  站得住的是：三類方法的搜索算子不同，而在相同準確度下抵達的解在部署成本空間的分佈是否不同，本次檢索範圍內未見系統比較。v3 的動機應是「建立能公平比較三類方法的平台」，不是「因為搜索領域不同」。
status: active
date: 2026-11-20
cites: ["[[THRESHOLD_NO_ADVANTAGE]]", "[[experiments/rcg/README]]"]
---

# v3 為什麼開發：建構式演算法的定位（文獻檢核）

> 來源：2026-11-20 的文獻調查（約 18 次檢索加一次補充檢索）。
> 標記：**[文獻]** 文獻明確支持｜**[推論]** 由文獻推得｜**[未見]** 本次檢索範圍內未見。

## 0. 一句話

原本的主張「建構式生長演算法的搜索領域不在梯度下降／EDA 的範圍裡」**過強，而且有大量先例**。
可以成立的是較窄的版本：**三類方法的搜索算子不同；在相同準確度下，它們實際抵達的解在部署成本空間的分佈是否不同，還沒有人系統比較過。**
這是一個需要用實驗回答的問題，v3 就是回答它的工具。

## 1. 主張逐項判定

| 層面 | 判定 | 理由 |
|---|---|---|
| 表達能力：建構式網路在不在梯度法的假設空間外 | **不成立** [文獻] | 閾值閘就是二值輸出的感知器；BNN 權重與激活就在 {-1,+1}。只要架構和位元數足夠，梯度法都能表示 RCG、C1、C3 產生的網路。 |
| 搜索算子：做法是否不同 | **成立，但不是新發現** [文獻] | tiling、upstart、tower/pyramid、Hamming Clustering 在 1989–2009 年就建立了「不做端到端反向傳播、逐步加神經元」的路線。cascade-correlation 在單一神經元上仍用梯度上升，所以「建構式」和「梯度」不是互斥的分類。 |
| 和 EDA 的區隔 | **RCG 大致不成立；資料驅動的 C1/C3、residual-firing 部分成立** [文獻] | 最大立方＋set cover 就是 Quine–McCluskey／Espresso 的骨架；用 LP/ILP 判定閾值函數並合併節點是閾值邏輯合成（TLS）的標準步驟。對 ALU、乘法器這類完全指定的函數，RCG 解的就是 EDA 問題本身。 |
| 實際抵達的解分佈 | **未證實，也未否證** [未見] | 有間接證據顯示不同搜索程序會抵達不同的解（梯度法在隨機 parity 上失效；MIP/CP 訓練的 BNN 在小資料下泛化較好），但沒有找到「同任務、同準確度下比較三類方法的 fan-in、突觸數、深度、權重分佈」的研究。 |
| 工具鏈 | **成立（弱主張）** [推論＋未見反例] | SNN 工具以 surrogate-gradient 加設計空間探索為主，LUT 網路工具以 QAT 加 LUT 映射為主，TLS 工具以布林網表為輸入。沒有找到把三者放在同一個 tick 級成本模型下比較的平台。 |

## 2. 三條路線各自的位置

### 2.1 建構式

- **Tiling**（Mézard & Nadal 1989）：從零逐層生長前饋閾值網路，學任意布林函數，保證收斂。
- **Upstart**（Frean 1990）：用「修正錯誤開啟／錯誤關閉」的子單元遞迴生長，概念上接近 residual-firing growth 的「過興奮／過沉默」分流。
- **Cascade-Correlation**（Fahlman & Lebiere 1990）：一次加一個隱藏單元並凍結，候選單元用梯度上升去對齊殘差。
- **Parekh, Yang & Honavar 2000**：系統整理各種建構式演算法並證明收斂，把它們的差異描述成歸納偏差與表示偏差。這是「搜索領域不同」最早的正式說法。
- **Muselli 一系**（Hamming Clustering 2002、Switching Neural Network 2006）：從資料聚類成立方或 AND-OR 規則，再組成網路。**這是和 C1/C3、RCG 的「資料→立方覆蓋→網路」流程最接近的先例。**
- 已知權衡：這類演算法多半保證訓練集零誤差，但 Śmieja 1993 指出它們的平均泛化低於反向傳播。

### 2.2 EDA（閾值邏輯合成）

- **LSAT**（Oliveira & Sangiovanni-Vincentelli 1991）：受兩層邏輯最小化啟發的兩層閾值閘網路合成，是 RCG「立方覆蓋→閾值閘」最直接的前身（只取得摘要，未確認細節）。
- **TELS**（Zhang, Gupta, Zhong & Jha 2005）：用 ILP 判定閾值函數、合併節點、支援 fan-in 限制；它的定理說明為什麼 OR 可以併入閾值閘。
- 以 on/off-set 立方建 LP 約束、用 ILP 合併兩個節點成一個閘：與 RCG 的 pairwise LP merge 幾乎同構。
- 規模限制相同：TLS 的 ILP 判定常見只適用 6–9 個輸入，這和 RCG 在 8-bit ALU 必須改用 bit-sliced 分解是同一個問題。**這是兩者共有的局限，不是區隔點。**

### 2.3 梯度

- 梯度法已經涵蓋離散、稀疏、低 fan-in 的閘級網路：LogicNets／PolyLUT／NeuraLUT、NullaNet（梯度訓練後交給 ESPRESSO 做邏輯最小化）、可微分邏輯閘網路。
- 梯度驅動的生長（GradMax、NeST、Firefly）與建構式生長的差別在**觸發準則**（梯度範數 vs. 殘差／發火統計），結構空間高度重疊。
- 可達性的已知盲點：Shalev-Shwartz et al. 2017 的隨機 parity 實驗，以及 Icarte et al. 2019 的 MIP/CP 訓練 BNN。

## 3. 最接近的先例

| 先例 | 類型 | 和本專案的差異 |
|---|---|---|
| LSAT 1991 | EDA | 只有兩層、以閘數為目標；不處理延遲、突觸數、泛化 |
| TELS 2005 | EDA | 輸入是布林網表不是資料；目標是閘數與互連 |
| 2nd-order TLN 合併、閾值正規化 | EDA | 不涉及學習或 SNN 時序 |
| Subirats et al. 2008 | EDA／建構式交界 | 依變數影響力分裂，不做立方覆蓋；沒有部署成本評估 |
| Muselli：Hamming Clustering、Switching NN | 建構式 | 目標是可解釋分類，不是硬體成本 |
| Tiling／Upstart／Parekh 2000 | 建構式 | 用感知器類演算法訓練單元；不評估 fan-in、突觸、FPGA 成本 |
| NullaNet／NullaNet Tiny | 梯度＋EDA | 結構由梯度決定，EDA 只做後處理；目標是 LUT |
| LogicNets／PolyLUT／NeuraLUT | 梯度＋EDA 映射 | 成本指標與本專案重疊，但不比較建構式方法 |
| Icarte et al. 2019 | 組合最佳化 | 固定架構、只搜權重；不談硬體成本 |
| IWLS 2020 競賽 | EDA＋ML | 把「從樣本學布林函數」定義為不完全指定函數的邏輯合成；目標是 AIG 閘數 |

## 4. 可以寫進 v3 的三個版本

**版本 A（方法論，現在就能寫）**

> BioIntegrator 的建構式演算法（RCG、C1/C3、residual-firing growth）是一類不經端到端梯度、以殘差或覆蓋驅動的離散搜索程序，直接在「結構＋小整數權重」空間中生成閾值網路，位於建構式神經網路學習與閾值邏輯合成的交界。它的搜索算子和梯度法、EDA 都不同。

必須同時承認：RCG 的立方覆蓋＋LP 合併是 TLS 既有技術的重組。

**版本 B（實證，最有價值，需要實驗）**

> 在相同任務與相同準確度約束下，建構式演算法抵達的網路在部署成本空間（突觸數、fan-in、深度＝tick 延遲、權重集合）中，佔據梯度法與 EDA 很少抵達的區域。

需要的實驗：

1. 同任務三方比較：完全指定的函數（ALU、乘法器、MCNC／IWLS 基準），以及不完全指定的資料（IWLS 2020、Stringer 2021）。
2. 公平的梯度基線：權重限制在 {-1,0,+1} 或小整數，加 fan-in 正則或剪枝，掃多個 seed 與超參數。
3. 公平的 EDA 基線：ABC 合成後一對一映射、TELS 類 ILP 合併、cut-pruning 閾值映射，在相同 fan-in 上限下比較。
4. 畫 Pareto 前緣，報告建構式解是**支配**其他方法，還是只是落在不同位置。
5. 可達性測試：以建構式解初始化梯度訓練看是否穩定；從隨機初始化出發的梯度法有多少比例能抵達同等成本的解。
6. 把「不同」量化：權重直方圖、fan-in 分佈、輸入選擇的 Jaccard 重疊。

**提醒**：Stringer 2021 的結果是閾值網路沒有勝過 ridge（見 [[THRESHOLD_NO_ADVANTAGE]]）。版本 B 很可能只在布林或組合結構明顯的任務上成立，主張時要限定任務類別。

**版本 C（工具鏈缺口，最弱但最容易成立）**

> 本次檢索範圍內未見能在同一 tick 級模型與同一組成本指標下，比較建構式、梯度、EDA 三類方法的平台。

需要一份檢索紀錄（檢索式、資料庫、日期）。「未見」不等於「不存在」。

## 5. 對 v3 的意義

1. **缺口是「比較」的缺口，不是「新搜索領域」的缺口。** 三個社群（建構式學習、TLS、梯度式 LUT／邏輯網路）各自成熟，但很少互相比較。
2. **建議的動機段落：**
   > 建構式生長、梯度訓練與閾值邏輯合成都能產生閾值／脈衝網路，但三者的搜索程序不同，且從未在統一的部署成本模型下比較過。BioIntegrator 的目的是提供這個比較基礎，並用它檢驗一個可否證的假說：建構式方法在特定任務類別上，會抵達梯度法與 EDA 很少抵達的低成本區域。
3. **負面結果是資產**：Stringer 2021 上「閾值網路沒有勝過 ridge」是平台已經產出的第一個結論，說明平台能產生否定性證據。
4. **v3 必須有的基線**：TELS 類 ILP 閾值合成、ABC＋閾值映射、BNN/QAT＋fan-in 剪枝、LogicNets 類 LUT 網路、至少一種經典建構式演算法（tiling 或 upstart）、ridge 線性解碼。沒有 EDA 基線，RCG 的 ALU 結果（見 [[experiments/rcg/README]]）無從判斷優劣。

## 6. 寫作時的注意事項

- 「表達能力」和「可達性」要分開寫。沒有可達性實驗時，任何「梯度法找不到」的說法都會被表達能力論證直接反駁。
- 不要用「建構式 vs. 梯度」二分，改用「搜索算子：殘差／覆蓋驅動 vs. 梯度驅動」。
- 引用 TELS 時註明版本：會議版（DATE 2004）和期刊版（TCAD 2005）報告的閘數減少幅度不同。

## 參考文獻

- Mézard & Nadal (1989). Learning in feedforward layered networks: the tiling algorithm. *J. Phys. A* 22:2191–2203.
- Frean (1990). The upstart algorithm. *Neural Computation* 2:198–209.
- Fahlman & Lebiere (1990). The cascade-correlation learning architecture. *NIPS 2*, 524–532.
- Oliveira & Sangiovanni-Vincentelli (1991). LSAT. *ICCAD*, 130–133. doi:10.1109/ICCAD.1991.185211
- Śmieja (1993). Neural network constructive algorithms: trading generalization for learning efficiency? *CSSP* 12(2):331–374. doi:10.1007/BF01189880
- Parekh, Yang & Honavar (2000). Constructive neural-network learning algorithms for pattern classification. *IEEE TNN* 11(2):436–451. doi:10.1109/72.839013
- Muselli & Liberati (2002). Binary rule generation via Hamming Clustering. *IEEE TKDE* 14(6):1258–1268. doi:10.1109/TKDE.2002.1047766
- Zhang, Gupta, Zhong & Jha (2005). Threshold network synthesis and optimization (TELS). *IEEE TCAD* 24(1):107–118. doi:10.1109/TCAD.2004.839468
- Muselli (2006). Switching neural networks. doi:10.1007/11731177_4
- Subirats, Jerez & Franco (2008). *IEEE TCAS-I* 55(10):3188–3196. doi:10.1109/TCSI.2008.923432
- Gowda et al. (2011). Identification of threshold functions and synthesis of threshold networks. *IEEE TCAD* 30(5):665–677. doi:10.1109/TCAD.2010.2100232
- Neutzling et al. (2015, 2019). Threshold logic synthesis based on cut pruning. doi:10.1109/ICCAD.2015.7372610；doi:10.1109/TCAD.2018.2834434
- Shalev-Shwartz, Shamir & Shammah (2017). Failures of gradient-based deep learning. *ICML*. arXiv:1703.07950
- Toro Icarte et al. (2019). Training binarized neural networks using MIP and CP. *CP*, LNCS 11802:401–417. doi:10.1007/978-3-030-30048-7_24
- Rai et al. (2020). Logic synthesis meets machine learning (IWLS 2020). arXiv:2012.02530
- Evci et al. (2022). GradMax. arXiv:2201.05125
- NullaNet arXiv:1807.08716；NullaNet Tiny arXiv:2104.05421；PolyLUT arXiv:2309.02334；NeuraLUT arXiv:2403.00849
