---
type: 證據彙整
purpose: 「找不到」的證據到什麼程度？在閾值網路上，「連權重都找不到」「找不到最小電路」「就算允許任何預測器也學不會」「梯度法特有盲點」這四層最壞情況結果各自說了什麼、又沒說什麼？
summary: |
  四層不可能性由窄到寬：固定架構下找權重 NP 完全（Blum & Rivest 1992）、找最小電路 NP 困難（Hirahara 2022，部分函數版）、PAC 學習小閾值網路在密碼假設下困難（Kearns & Valiant 1994；Klivans & Sherstov 2006）、梯度法在隨機 parity 上沒有訊號（Shalev-Shwartz 等 2017）且初始化剪枝只留下層比例（Frankle 等 2021）。
  它們全部是最壞情況或漸近的結果，不排除「在某一類有結構的任務上找到小網路」；小 n 可用 SAT 精確求解，且 Blum & Rivest 自己指出換網路或編碼可讓訓練變容易。
  所以專案能主張的版本必須限定任務類別，並附上小 n 的精確最優解來量「離最優多遠」。
status: active
date: 2026-11-22
cites: ["[[V3_WHY_CONSTRUCTIVE]]", "[[V3_INIT_GROWTH_LITREVIEW]]"]
---

# 「找不到」的四層證據：閾值網路的最壞情況困難性

> 來源：2026-11-22 的整理，內容出自使用者提供的一份四層論證草稿。
> 標記沿用本專案慣例：**[文獻]** 文獻明確支持｜**[推論]** 由文獻推得｜**[未見]** 本次檢索範圍內未見。
> 書目核對：每篇的 DOI、卷期、頁碼都在 2026-11-22 對過 Crossref 或 OpenAlex；scite 這次無法使用（方案未開通），所以**沒有**跑 `check_claim` 的引用語句統計。正文的引述只到摘要與定理陳述的層級，沒有逐句核對全文。

## 0. 一句話

這四層結果合起來只證明一件事：**沒有任何一個演算法能對所有閾值網路訓練問題都在最壞情況下有效率**（而且若標準密碼假設成立，有些小閾值網路本身就被 PAC 學習排除）。它們不證明「對你的任務也找不到」。
因此專案可以主張的版本是：**在某一類有結構的任務上**，建構規則能比「稠密網路加剪枝」更直接地找到小網路——而這句話必須限定任務類別，並用在小 n 上的精確最優解量出「離最優還差多少」。

## 1. 四層的關係

每一層放寬前一層的限制：

| 層 | 被放寬的是什麼 | 還是困難嗎 | 代表結果 |
|---|---|---|---|
| 一 | 架構固定，只找權重與閾值 | 是，NP 完全（最窄） | Blum & Rivest 1992；Judd 1987 |
| 二 | 架構不限，要求「最小」電路 | 是，NP 困難（部分函數版） | Hirahara 2022 |
| 三 | 不限輸出形式（improper），只要多項式時間的預測器 | 在密碼假設下是 | Kearns & Valiant 1994；Klivans & Sherstov 2006 |
| 四 | 連演算法類別都固定（梯度法） | 實證上有系統性盲點 | Shalev-Shwartz 等 2017；Frankle 等 2021 |

換句話說：第一、二層是「**proper** 學習」的困難（輸出必須是同一種網路、甚至同樣大小），第三層才是真正強的「**improper** 學習」困難，第四層不是不可能性定理，而是「這個特定方法類別看不到訊號」的實證加部分理論。

## 2. 第一層：架構固定時，連權重都很難找

### 2.1 Blum & Rivest（NIPS 1988／Neural Networks 1992）

- **設定** [文獻]：2 層、3 個節點、n 個輸入的網路。所有輸入接到兩個隱藏節點 N1、N2，N1、N2 的輸出接到輸出節點 N3，每個節點計算輸入的線性閾值函數。
- **結果** [文獻]：判斷「是否存在一組權重與閾值，讓這個網路對給定的訓練樣本產生一致的輸出」是 NP 完全。論文也把它延伸到其他簡單網路（例如權重限制在 {+1, −1}、k 個隱藏節點的多項式大小網路）。
- **最關鍵的一句（作者的但書）** [文獻]：原文說「given a training problem that is hard for some network, there might exist a different network and encoding of the input that make training easy」。作者在摘要也明白寫出：這結果指出**為訓練問題找到合適的網路與輸入編碼**很重要。
- **靈感來源** [文獻]：Judd 1987 證明更一般（但更不規則）的問題是 NP 完全——「給定一個網路和一組訓練樣本，是否存在一組邊權重讓網路符合所有樣本」。Judd 的網路隱藏節點數隨輸入成長、接線不規則；Blum & Rivest 的貢獻是把它縮到一個具體、非常簡單的網路。
- **對本專案的意義** [推論]：就算你已經知道「3 個神經元就夠了」，要找出那 3 個神經元的權重，最壞情況下仍是困難的。但**「換一個更大的網路」正是文獻自己指出的出路**，這是「先稠密、再剪枝」有效的第一個理由。

### 2.2 第二層：找「最小」的電路是困難的（Hirahara, FOCS 2022）

- **結果** [文獻]：證明「學習程式」與 **MCSP 的部分函數版本** 在隨機化多項式時間多對一歸約下是 NP 困難（摘要原文：prove NP-hardness of learning programs under randomized polynomial-time many-one reductions；並證明 partial function variant of MCSP 的 NP 困難性）。
- **「部分函數」是什麼** [文獻＋推論]：真值表上有一些輸入標成「不在乎」（f: {0,1}ⁿ → {0,1,*}）。從資料學習時，**沒看過的輸入本來就是「不在乎」**；IWLS 2020 這類「從樣本學布林函數」的設定也是這樣。所以在這個設定下，「從樣本找出最小電路」已被證明是 NP 困難的。
- **為什麼這是晚解的問題** [文獻]：Hirahara 的摘要指出，這是計算學習理論長期的開放問題（Ko 在 COLT 1990／SICOMP 1991 提出，並證明不存在相對化證明）；他克服了 Ko 的相對化障礙。
  - Levin 1973 的「universal sequential search problems」是這個問題線最早的結果之一，但**「Levin 因為想先解 MCSP 而延後發表」是轉述，不是 Hirahara 摘要的內容**；Allender & Das 2017 的引言以「據報導（it has been reported）」轉述 Levin 自己的說法（Levin 2003, personal communication）。引用時請寫成轉述，不要寫成定理。
- **完整函數版 MCSP 迄今未解** [文獻]：完整版是否 NP 困難仍是開放問題。已知的是條件性的證據（Kabanets & Cai 2000）：若 MCSP 在多項式時間內可解，會與某些密碼學假設衝突——Allender & Das 的引言把這件事寫成「BPP^MCSP 包含密碼學家通常假設困難的問題，包括離散對數與數個 lattice 問題」，而整數分解甚至落在 ZPP^MCSP。**「分辨偽隨機函數與真隨機函數」是這條線的通俗說法，本文沒有逐字核對 Kabanets & Cai 原文的定理編號。**
- **對本專案的意義** [推論]：「最小」是全域性質；要求最小，就把問題推到 NP 困難。這正好對應 v3 的立場：**不要主張全域最小，要主張「在預算內找到的解離小 n 的最優解有多近」**。

## 3. 第三層：就算允許用任何網路，還是學不會

前兩層要求輸出的網路有特定形狀或大小（**proper** 學習）。這一層更強：學習者可以輸出**任何**多項式時間可計算的預測器（**improper** 學習），還是不行。

### 3.1 Kearns & Valiant（JACM 1994）

- **結果** [文獻]：若布林公式、確定性有限自動機或常數深度閾值電路存在多項式時間學習演算法，將對密碼學與數論造成戲劇性後果。
- **具體假設** [文獻]：假設破解 RSA、分解 Blum 整數（模 4 餘 3 的合成數）、判定二次剩餘是困難的，那麼學習上述類別也困難。摘要特別強調這些結果是 **representation-independent**：不論學習者選哪種語法形式表示假設，結果都成立。
- **對本專案的意義** [推論]：常數深度閾值電路就是小型閾值網路。所以「有些小型閾值網路本身就是密碼函數」；能有效率學會它們，就等於破解加密。

### 3.2 Klivans & Sherstov（FOCS 2006；期刊版 JCSS 2009）

- **結果（FOCS 2006 版，Theorem 1.1）** [文獻]：假設 n 維中 n^ε 個 heavy 半空間的交集可 PAC 學習（ε > 0 為常數），則存在多項式時間演算法解 Õ(n^1.5)-uSVP（唯一最短向量問題）。
- **另一條（light 半空間，Theorem 1.2）** [文獻]：若 n^ε 個 light 半空間的交集可 PAC 學習，則有多項式時間**量子**演算法解 Õ(n^1.5)-SVP 與 Õ(n^1.5)-SIVP。
- **延伸到深度 2 網路（Theorem 1.3）** [文獻]：若 polynomial-size depth-2 circuits of majority gates 可 PAC 學習，則有多項式時間解 Õ(n^1.5)-uSVP，以及量子多項式時間解 Õ(n^1.5)-SVP、Õ(n^1.5)-SIVP。這是 representation-independent 的結果（論文自己強調是 first representation-independent hardness results for PAC learning intersections of halfspaces）。
- **「半空間的交集」為什麼等於兩層閾值網路** [推論]：第一層是多個閾值神經元，第二層做 AND；而 AND 可用一個多數閘（給它一個負的常數輸入）實現，所以交集 ⊆ 深度 2 多數電路。**這是推論，不是論文原句**；論文是分開陳述 Theorem 1.1–1.3 再證明包含關係。
- **版本注意**：Õ(n^1.5)-uSVP 這個係數出自 **FOCS 2006** 版；期刊版（JCSS 2009）的定理編號與陳述**本文未逐條核對**。引用時請指明版本。
- **對本專案的意義** [推論]：在 lattice 問題的最壞情況困難性假設下，PAC 學習帶閾值激活的兩層網路是困難的。任何生長規則、任何訓練方法，都不可能對所有小網路都有效。

## 4. 第四層：梯度方法特有的盲點（實證，不是不可能性定理）

### 4.1 Shalev-Shwartz、Shamir & Shammah（ICML 2017）

- **結果** [文獻]：描述四類簡單問題，梯度法在其中「失敗或遭遇顯著困難」；用實驗說明，並給出理論解釋（梯度中關於目標函數的資訊量、訊噪比、條件數、平坦激活）。
- **隨機 parity 的具體數字** [文獻]：目標是隨機 parity（v* 均勻隨機），輸入維度 d；用寬度 10d 的單隱藏層 ReLU 網路加線性輸出。**d 增加到 30 左右時，合理的訓練時間內完全看不到超過隨機的進展。**
- **理論上的說法** [文獻]：在固定點 w，梯度對目標函數的變異數 ≤ G(w)²/2^d，即隨機 parity 下梯度幾乎不含目標的資訊；且**這與架構選擇無關**（加寬加深不會幫助）。作者也指出：困難來自 v* 是隨機未知的；若 v* 已知且固定（例如全 parity），有適當的 LSTM 可以解。
- **對本專案的意義** [推論]：小網路明明存在（parity 可由該架構表示），梯度卻得不到訊號。這支持「搜尋算子不同、可達性不同」的動機，但它是**這個方法類別的盲點**，不是「學不會」的定理。

### 4.2 Frankle、Dziugaite、Roy & Carbin（ICLR 2021）

- **結果** [文獻]：評估 SNIP、GraSP、SynFlow 與初始化時的幅度剪枝。這些方法**勝過隨機剪枝**，但**仍低於訓練後再剪枝的準確率**。
- **最關鍵的發現** [文獻]：與訓練後剪枝不同，把這些方法在**每一層內**選出的遮罩隨機打亂，或重新抽樣未被剪掉權重的初始值，準確率**維持甚至提高**。因此，這些方法逐個權重的剪枝決定，可以換成「每層剪多少比例」這樣一個簡單的選擇。
- **補充** [文獻]：同樣的 SNIP／SynFlow／幅度剪枝若改成「初始化後、訓練中」才剪，準確率更高，而且對上述打亂／重抽樣變得敏感。也就是說，困難是「在初始化時剪」這件事本身帶來的。
- **對本專案的意義** [推論]：這和 v2 的 init_vs_random 結果同向——訓練前決定的結構細節，大多沒有留下來；留下來的是層比例與稀疏度分配。同時它也說明：**彩票假說說小子網路存在，但目前找到它仍然需要先把大網路訓練好**。

## 5. 這些結果「沒有」說什麼

1. **它們都是最壞情況或漸近的結果** [推論]：說的是「沒有方法能對所有函數都有效」，不是「對你的任務也找不到」。乘法器、加法器這類有結構的函數，本來就不在這些困難實例裡。
2. **小規模可以精確搜尋** [推論]：大約 6 到 8 個變數以內，用 SAT 精確合成就能找到真正的最小電路（本專案 TLS 的文獻回顧也記載 ILP 判定常見只適用 6–9 個輸入）。困難性隨 n 指數成長，小 n 不受影響。
3. **放大網路可以讓搜尋變容易** [文獻]：Blum & Rivest 自己指出，換一個更大的網路或不同的輸入編碼，訓練可能就變容易。這是「先稠密、再剪枝」能贏過「直接長小網路」的原因，也正是目前觀察到的現象。
4. **第四層不是定理** [推論]：Shalev-Shwartz 等與 Frankle 等給的是「這個方法類別在這些問題上失敗」的證據，不是「所有方法都不行」。用它來反駁梯度法是正當的，用它來證明「只有建構式可行」則過強。

## 6. 專案可以主張的版本

把上面四層摺疊成一句可寫進論文的話：

> **在某一類有結構的任務上**（例如由已知結構生成、輸入維度小、輸出對輸入單調或有分解結構的布林函數），建構規則能比「稠密網路加剪枝」更直接地找到小網路；這個差距必須以「同預算下的成本—準確度曲線」加上「小 n 的精確最優解」來量。

三個必備的限定：

| 限定 | 為什麼 | 怎麼做 |
|---|---|---|
| 限定任務類別 | 四層困難性都是最壞情況；不限定類別，主張會被 Blum & Rivest 直接反駁 | 明確列出任務族（乘法器、加法器、IWLS 2020 的子集…），並說明生成結構 |
| 附小 n 精確最優解 | 「找不到最小」在 n 大時是定理，但在小 n 可精確求解 | 6–8 個變數以內用 SAT／窮舉求真正最小，回報「解與最優的差距」 |
| 與稠密＋剪枝同預算比較 | 否則無法區分「方法好」與「預算多」 | 固定運算數或參數量，比成本—準確度曲線（呼應 Hueber et al. 2023 的算法） |

這個版本和 `docs/V3_WHY_CONSTRUCTIVE.md` 的結論一致：那裡的「版本 B（實證）」要求的正是「同任務、同準確度下比較三類方法的成本分佈」，本篇提供的是**為什麼這個比較不會被理論結果一票否決**的辯護。

## 7. 書目核對狀態

| 文獻 | 核對到什麼程度 | 殘留風險 |
|---|---|---|
| Blum & Rivest 1992 | Crossref 卷期頁碼；NIPS 1988 全文（經 Jina reader）讀過摘要與結論 | 1992 版與 1988 版的定理編號未逐一對照 |
| Judd 1987 | 只透過 Blum & Rivest 的引言轉引；未取得 Judd 原文 | 轉引，不是直接核對 |
| Hirahara 2022 | Crossref DOI＋ECCC TR22-119 摘要全文 | FOCS 版與 ECCC 版的定理編號未對照 |
| Kearns & Valiant 1994 | Crossref 卷期頁碼＋OpenAlex 摘要 | 摘要外的定理細節未核對 |
| Klivans & Sherstov 2006 | Crossref DOI＋作者網站 PDF 全文（Theorem 1.1–1.3 逐條讀過） | 期刊版 JCSS 2009 的定理編號未對照 |
| Kabanets & Cai 2000 | Crossref 頁碼＋Allender & Das 2017 的轉述 | 未讀 Kabanets & Cai 原文；「分辨偽隨機函數」一語為轉述 |
| Shalev-Shwartz 等 2017 | PMLR 頁碼＋arXiv PDF 全文（§2 讀過） | 無 |
| Frankle 等 2021 | arXiv:2009.08576 摘要＋HTML 全文（§1、§5 讀過） | 無 |

## 參考文獻

- Blum, A. L., & Rivest, R. L. (1992). Training a 3-node neural network is NP-complete. *Neural Networks*, 5(1), 117–127. https://doi.org/10.1016/S0893-6080(05)80010-3
- Blum, A. L., & Rivest, R. L. (1988). Training a 3-node neural network is NP-complete. *Advances in Neural Information Processing Systems 1*, 494–501.
- Frankle, J., Dziugaite, G. K., Roy, D. M., & Carbin, M. (2021). Pruning neural networks at initialization: Why are we missing the mark? *ICLR 2021*. arXiv:2009.08576. https://arxiv.org/abs/2009.08576
- Hirahara, S. (2022). NP-hardness of learning programs and partial MCSP. *FOCS 2022*, 968–979. https://doi.org/10.1109/FOCS54457.2022.00095（預印本：ECCC TR22-119）
- Judd, J. S. (1987). Learning in networks is hard. *Proceedings of the First International Conference on Neural Networks*, 685–692.
- Kabanets, V., & Cai, J.-Y. (2000). Circuit minimization problem. *STOC 2000*, 73–79. https://doi.org/10.1145/335305.335314
- Kearns, M., & Valiant, L. (1994). Cryptographic limitations on learning Boolean formulae and finite automata. *Journal of the ACM*, 41(1), 67–132. https://doi.org/10.1145/174644.174647
- Klivans, A. R., & Sherstov, A. A. (2006). Cryptographic hardness for learning intersections of halfspaces. *FOCS 2006*, 553–562. https://doi.org/10.1109/FOCS.2006.24
- Klivans, A. R., & Sherstov, A. A. (2009). Cryptographic hardness for learning intersections of halfspaces. *Journal of Computer and System Sciences*, 75(1), 2–12. https://doi.org/10.1016/j.jcss.2008.07.008
- Levin, L. A. (1973). Universal sequential search problems. *Problems of Information Transmission*, 9(3), 265–266.
- Shalev-Shwartz, S., Shamir, O., & Shammah, S. (2017). Failures of gradient-based deep learning. *ICML 2017*, PMLR 70, 3067–3075. https://proceedings.mlr.press/v70/shalev-shwartz17a.html
