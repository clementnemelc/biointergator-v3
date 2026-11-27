---
type: 證據彙整
purpose: 「閾值網路勝過布林電路」在深度、閘數、硬體成本三個層次上分別被證明到什麼程度？v3 在完全指定函數上真正的對手應該是誰？
summary: |
  三層結論不同：深度優勢已被證明（Siu & Roychowdhury 1992／1994：多數相加深度 2、乘法與除法深度 3，且深度最優），閘數優勢有實驗支持但比的是「閾值 EDA 對布林 EDA」（TELS 2005：閘數最多減 80.0%、互連最多減 70.6%，平均 22.7%／12.6%），而「建構或學習出來的閾值網路在硬體成本上勝過閾值 EDA」這次檢索沒有找到。
  v3 若只贏 ABC 這類布林 EDA，會被判成「閾值邏輯的功勞」；真正的對手是 TELS、cut pruning，而「用 SNN 的硬體單位（突觸、tick、脈衝、權重位元）比較兩者」目前沒有人量過，這是可做的實驗。
  深度優勢是最有理論支撐的切入點，但必須同時付得起規模與權重位元數，否則「常數深度」只是理論上的。
status: active
date: 2026-11-23
cites: ["[[V3_WHY_CONSTRUCTIVE]]", "[[V3_NEIGHBORS]]", "[[V3_NOTFOUND_HARDNESS]]"]
---

# 閾值網路「勝過」布林電路：三層證據與 v3 的正確對手

> 來源：2026-11-23 的整理，內容出自使用者提供的一份三層論證草稿。
> 標記沿用本專案慣例：**[文獻]** 文獻明確支持｜**[推論]** 由文獻推得｜**[未見]** 本次檢索範圍內未見。
> 核對方式：Siu & Roychowdhury、TELS、Neutzling 都讀到摘要／摘要頁；scite 這次不可用（方案未開通），沒有引用語句統計。逐項狀態見 §7。

## 0. 一句話

「勝過」要分三層講：**深度**上的優勢有定理；**閘數**上的優勢有實驗，但比的是兩種 EDA；**硬體成本**上「建構或學習出來的閾值網路勝過閾值 EDA」則**沒有找到證據**。
v3 如果只贏布林 EDA，審稿人會說那是閾值邏輯的功勞；這件事必須在寫作與實驗設計上都先處理。

## 1. 三層對照

| 層   | 主張                        | 對手是誰              | 證據強度        | 對 v3 的用法       |
| --- | ------------------------- | ----------------- | ----------- | -------------- |
| 一   | 常數深度的閾值網路可以做乘法            | 公式／常數深度 AND-OR 電路 | **定理** [文獻] | 低延遲的理論背書       |
| 二   | 閾值邏輯合成工具的閘數比布林合成工具少       | 布林 EDA（如 ABC 類）   | **實驗** [文獻] | 不能用來主張 v3 的方法贏 |
| 三   | 建構或學習出來的閾值網路，硬體成本勝過閾值 EDA | TELS、cut pruning  | **未見** [未見] | 這才是 v3 要打的仗    |

## 2. 第一層：深度優勢已被證明

### Siu & Roychowdhury（NIPS 1992；SIAM J. Discrete Math. 1994）

- **結果** [文獻，摘要原文]：「iterated addition can be computed by depth-2 ANN, and multiplication and division can be computed by depth-3 ANNs with polynomial size and polynomially bounded integer weights」。而且「it follows from known lower bound results that these ANNs are optimal in depth」。
- **對照** [文獻]：只用無界 fan-in 的 AND、OR、NOT 的常數深度電路，連 parity 都需要指數大小（Furst–Saxe–Sipser 1984、Håstad 1986）；Siu & Roychowdhury 的摘要則指出，傳統邏輯電路要算 product 或 quotient 至少需要 Ω(log n / log log n) 深度，除非容許指數大小。
- **optimal in depth 的意思** [文獻＋推論]：深度 2 算多數相加、深度 3 算乘法是**下界匹配**的結果，不是「我們找到一個深度 3 的做法」而已。這一點比草稿寫的更強，值得在論文裡明確引用。
- **限制** [推論]
  - 這是「固定常數深度」下的比較。深度不限時，一個閾值閘可以用多項式個布林閘模擬，兩邊大小只差多項式倍，沒有被證明有大差距。
  - 「多項式大小」的常數可能很大；權重是「多項式有界的整數」，實際位元數要對硬體付得起。
  - 這個結果是**存在性**的：它說「存在」這樣的網路，沒有說「你的生長規則找得到」。

**跟 v3 的關係** [推論]
- 在 SNN 上深度就是 tick 數，也就是延遲。所以「閾值網路可以用常數深度做乘法」直接對應到「低延遲」，這是有理論保證的優勢。
- 但必須同時檢查規模與權重位元數；否則「常數深度」只是理論上的，實作上會被 fan-in 與權重精度吃回去。

## 3. 第二層：閾值 EDA 勝過布林 EDA（有實驗，但對手選錯）

### TELS（Zhang、Gupta、Zhong、Jha，IEEE TCAD 2005）

- **結果** [文獻，摘要原文]：56 個多輸出基準上，與傳統邏輯合成相比，閘數與互連數**最多**分別減少 80.0% 與 70.6%，**平均**減少 22.7% 與 12.6%；合成的網路結構上也較平衡。
- **版本注意** [未見]：會議版（DATE 2004）的數字不同（草稿寫「最多 77%、平均 52%，只報 10 個基準」），**本文沒有核對到 DATE 版的摘要原文**。引用時請指明版本，且以 TCAD 2005 的 80.0／70.6／22.7／12.6 為準。

### Cut pruning（Neutzling、Matos、Reis、Ribas、Mishchenko，ICCAD 2015）

- **結果** [文獻，摘要]：與當時最好的方法相比，threshold logic gate（TLG）數量減少 8%，邏輯深度減少 46%。
- **注意**：這裡的「8%」是**閘數**、「46%」是**深度**；不要把它們和 TELS 的互連數混在一起。

### 硬體層面的說法（草稿有，但本文沒核對到出處）

- 「在 FPGA 裡用閾值邏輯單元（二元感知器）取代部分邏輯，同時改善面積、功耗、效能」——**[未見]**。
- 「用閾值邏輯取代 LUT 的可程式陣列，能量延遲乘積最多比傳統 FPGA 低 50%」——**[未見]**。
- 「做加法器時 CMOS 邏輯面積比電阻式閾值邏輯小，但 16 選 1 多工器上閾值邏輯較小」——**[未見]**。
- 這三條在寫進論文前必須補 citation；它們正好是「閘數少不代表面積小」的關鍵證據，不能只靠轉述。

### 這層真正要注意的事 [推論]

- 這些比較是「**以閾值閘為目標的 EDA**」對「**以布林閘為目標的 EDA**」，兩邊都是 EDA，不是「學習出來的網路」對 EDA。
- 一個閾值閘比一個布林閘複雜，所以**閘數變少，不代表面積或能耗也變少**。草稿提到的那幾條硬體研究（即使尚未核對）都在說同一件事：結果依函數與製程而定。
- 對 v3 的直接後果：拿 ABC 當對手，贏了也只證明「閾值邏輯比布林邏輯好」，而這件事 TELS 2005 已經證明過了。

## 4. 第三層：沒有找到的證據

**[未見]** 在完全指定的函數（ALU、乘法器）上，「用建構式生長或學習得到的閾值網路，在閘數或成本上勝過閾值邏輯 EDA（TELS、cut pruning）」，本次檢索沒有看到。

這一層沒有證據，不代表不可能；代表**還沒有人把它當問題量過**。而 `V3_WHY_CONSTRUCTIVE` 已經判定，RCG 的立方覆蓋＋LP 合併是閾值邏輯合成的既有技術重組，所以「RCG 本身贏過 TLS」不能當預設，只能當待測假設。

## 5. 對 v3 的三個行動

### 5.1 對手要選對

- 在完全指定的函數上，該比的是 **TELS、cut pruning 這類閾值 EDA**，不是 ABC。
- 若真的要放 ABC，只能當「下限參考」，並在文中明說「這一欄是閾值邏輯的功勞，不是本方法的功勞」。

### 5.2 成本要用神經型態硬體的單位

- 閘數對 SNN 沒有直接意義。應該用成本表裡的：**突觸數、tick 數（深度）、每次推論的脈衝數、權重位元數**。
- 在這套單位下，閾值 EDA 與建構式方法誰比較好，**目前沒有人量過**——這是可以直接做的實驗，也是第三層空白的原因。
- 具體起手：取 TELS／cut pruning 在 4×4 乘法器上的網表，用 v3 的成本表換算成突觸數與 tick 數，再和建構式生長的結果比。這比「再贏一次 ABC」有資訊量。

### 5.3 深度優勢是最有理論支撐的切入點

- 如果建構規則能長出接近 Siu–Roychowdhury 那種常數深度的乘法網路，且權重位元數在硬體允許範圍內，那麼「延遲比布林電路低」這個主張有理論背書。
- 但要注意：Siu–Roychowdhury 的建構是**存在性**的，不是「你的生長規則找得到」。所以實驗要回報「你的網路深度 vs 理論上的 2／3」，而不是只回報「深度比 ABC 淺」。

## 6. 這個論證的弱點（自我檢查）

1. **第二層與第三層之間有斷層**：TELS 贏 ABC 是因為換了閘的種類，不是因為合成演算法比較聰明；v3 若也用閾值閘，贏 ABC 是理所當然，不構成貢獻。
2. **「深度」在 SNN 上不完全等於 tick 數**：如果一個閾值閘的 fan-in 大到需要多個週期，或權重位元數大到要拆成多個突觸，理論深度和實際 tick 會脫鉤。成本模型要能反映這一點。
3. **存在性 vs 可達性**：Siu–Roychowdhury 說「存在深度 3 的網路」，Blum & Rivest（見 `V3_NOTFOUND_HARDNESS`）說「找到那組權重最壞情況是 NP 完全」。兩者不矛盾，但合起來的意思是：**深度優勢是理論上的上限，能不能達到要看生長規則**。

## 7. 核對狀態

| 項目 | 核對到什麼程度 | 殘留風險 |
|---|---|---|
| Siu & Roychowdhury 1992（NIPS） | NeurIPS 摘要全文 | 與 1994 SIAM 版的定理編號未逐一對照 |
| Siu & Roychowdhury 1994（SIAM J. Discrete Math. 7(2):284–292） | Crossref 摘要全文（含 depth-2／3 與 optimal in depth） | 無 |
| Furst–Saxe–Sipser 1984、Håstad 1986 | 只引為標準結果；未逐一核對頁碼 | 引用前請補書目 |
| TELS（TCAD 2005） | Crossref／Princeton Pure 摘要全文（80.0／70.6／22.7／12.6、56 個基準） | 無 |
| TELS 的 DATE 2004 版 | **[未見]** 未取得摘要 | 草稿的 77%／52%／10 個基準未核對 |
| Neutzling 2015（ICCAD） | Crossref 書目（DOI 10.1109/ICCAD.2015.7372610）＋摘要片段（8%、46%） | 未讀全文 |
| FPGA 閾值邏輯／能量延遲乘積／CMOS vs 電阻式 | **[未見]** 沒有取得原始出處 | 這三條不能直接引用 |

## 8. 參考文獻

- Furst, M., Saxe, J. B., & Sipser, M. (1984). Parity, circuits, and the polynomial-time hierarchy. *Mathematical Systems Theory*, 17(1), 13–27.
- Håstad, J. (1986). Almost optimal lower bounds for small depth circuits. *STOC 1986*, 6–20.
- Neutzling, A., Matos, J. M., Reis, A. I., Ribas, R. P., & Mishchenko, A. (2015). Threshold logic synthesis based on cut pruning. *ICCAD 2015*, 494–499. https://doi.org/10.1109/ICCAD.2015.7372610
- Siu, K.-Y., & Roychowdhury, V. (1992). Optimal depth neural networks for multiplication and related problems. *NIPS 1992*, 59–64.
- Siu, K.-Y., & Roychowdhury, V. P. (1994). On optimal depth threshold circuits for multiplication and related problems. *SIAM Journal on Discrete Mathematics*, 7(2), 284–292. https://doi.org/10.1137/S0895480192228619
- Zhang, R., Gupta, P., Zhong, L., & Jha, N. K. (2005). Threshold network synthesis and optimization and its application to nanotechnologies. *IEEE Transactions on Computer-Aided Design of Integrated Circuits and Systems*, 24(1), 107–118. https://doi.org/10.1109/TCAD.2004.839468
