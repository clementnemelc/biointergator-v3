---
type: 證據彙整
purpose: v3 的組合（凍結已驗證結構＋局部規則＋統一成本表）在文獻裡有沒有直接重疊？KBANN、Tracr、Neural GPU、NALU、閘消去、Forward-Forward、局部損失前向梯度各佔哪個位置、又有什麼限制？
summary: |
  七條鄰近路線依「結構從哪來、用什麼訓練、是否凍結、是否算硬體成本」排開：KBANN 最接近「已知結構初始化＋訓練」（1990、1994），Tracr 是把程式編譯成權重（2023），Neural GPU 與 NALU 證明梯度能學會算術但不談成本（2015、2018 起），閘消去只是下界分析工具（2016、2022、2026），Forward-Forward 與局部損失前向梯度是不用反向傳播的局部目標（2022、2023）。
  每個元素都有前人做過，但「凍結已驗證結構＋片上三因子局部規則＋統一成本表」這個組合在這幾條路線裡沒有直接重疊；主張時要強調組合與比較，不是任何單一元素。
  KBANN 的「少量資料、規則幫助學習」可以當 v3 B2 的文獻依據，但它不凍結結構、用的是全域反向傳播，引用時必須寫明這個差距。
status: active
date: 2026-11-22
cites: ["[[V3_WHY_CONSTRUCTIVE]]", "[[V3_INIT_GROWTH_LITREVIEW]]", "[[V3_NOTFOUND_HARDNESS]]"]
---

# 鄰近路線定位：七條「結構或局部學習」路線與 v3 的關係

> 來源：2026-11-22 的整理，內容出自使用者提供的一份七路線比較草稿。
> 標記沿用本專案慣例：**[文獻]** 文獻明確支持｜**[推論]** 由文獻推得｜**[未見]** 本次檢索範圍內未見。
> 核對方式：主要論文都讀了出版社或 arXiv 的摘要／全文；scite 這次不可用（方案未開通），所以沒有引用語句層級的統計。逐篇核對狀態見 §12。
> 名詞：這裡的「閘消去」是 gate elimination（電路下界分析），不是訓練方法；若原意是別的，這一節要改寫。

## 0. 一句話

這七條路線沒有任何一條同時具備 v3 的三個要素：**凍結已驗證結構、片上局部規則、統一成本表**。
每一個要素單獨都有人做過（KBANN 做結構初始化、Forward-Forward 與局部損失做非反向傳播的局部學習、閘消去做「最小電路有多難」的下界），所以 v3 可以主張的是**組合與比較**，不是任何單一元素的新穎性。

## 1. 七條路線的位置

| 方法 | 結構從哪來 | 訓練方式 | 凍結？ | 考慮硬體成本？ | 最接近 v3 的地方 |
|---|---|---|---|---|---|
| KBANN（1990、1994） | 命題邏輯規則 → 網路拓撲與初值 | 全域反向傳播 | 否 | 否 | 「已知結構初始化＋訓練」 |
| Tracr（2023） | RASP 程式編譯成權重 | 原本不訓練（後續有微調研究） | —（結構就是編譯出來的） | 否 | 「把已知電路直接寫進權重」 |
| Neural GPU（2015 起） | 手工設計的卷積閘控循環架構 | 全域反向傳播 | 否 | 否 | 梯度「可以」學會精確二進位乘法 |
| NALU／iNALU（2018 起） | 手工設計的算術模組 | 全域反向傳播 | 否 | 否 | 「網路學算術」的另一條路線 |
| 閘消去（2016–2026） | — | 分析工具，不是訓練 | — | 理論閘數 | 「限制敏感度」可當生長預算的啟發式 |
| Forward-Forward（2022） | 一般網路 | 逐層局部目標（正／負樣本的好度） | 否 | 間接（適合類比硬體） | 不需要穿過黑盒子做反向傳播 |
| 局部損失前向梯度（2023） | LocalMixer | 局部損失＋前向梯度 | 否 | 間接 | 把維度詛咒用大量小局部損失拆開 |

## 2. KBANN（Towell & Shavlik，1990–1994）

**做法** [文獻]
1. 把一組**大致正確**的規則（命題 Horn 子句、無環）翻譯成網路拓撲與初始權重，讓網路在初始狀態下與規則的分類完全一致。
2. 用**基本上標準的**反向傳播（cross-entropy）修改網路。
3. 從訓練好的網路抽取修正過的規則（Towell & Shavlik 1993）。

- 對應關係是逐項的 [文獻]：最終結論 ↔ 輸出單元、支持事實 ↔ 輸入單元、中間結論 ↔ 隱藏單元、依賴關係 ↔ 加權連接。這正是「規則的依賴結構直接變成網路拓撲」。
- 翻譯完還有多個補充步驟：補上規則未提到的輸入特徵、在相鄰層之間加零權重連結、對所有權重加極小隨機擾動以避免對稱性問題。

**結果** [文獻]
- 在 promoter 與 splice-junction 兩個 DNA 序列任務上，KBANN 的泛化優於純經驗學習系統，也優於兩個「同時用理論與資料」的系統（EITHER、Labyrinth-k）。
- **對初始規則的錯誤很穩健** [文獻]：§5.9 的雜訊實驗顯示，即使把 30% 的反轉前項、或 50% 的多餘前項、或 10% 的規則刪除加進理論，KBANN 仍優於標準 ANN。作者自己的結論是「理論寧可說得太多，也不要說錯」。
- **不受多餘輸入特徵影響** [推論]：§5.9 明確說多餘前項（irrelevant antecedents）幾乎沒有影響；但「多餘輸入特徵」與「多餘前項」不是同一件事，這句在本文只算推論，沒有直接實驗對應。
- **訓練更快** [文獻，但有條件]：KBANN 論文有比較「訓練所需 epoch 數」，但最明確的表述是 §5.8 的圖 19：只保留結構、不保留聚焦權重的「structured network」**比 KBANN-net 更慢才訓練好**，而且泛化更差；論文由此主張優勢來自**結構＋聚焦權重的組合**。至於「KBANN 比標準 ANN 訓練更快」的逐項數字，本文沒有逐表核對；而「多個團隊發現基於知識的網路訓練更快」是常見的二手說法，本文同樣沒有逐一核對那些團隊的原始數字。引用時請回到 KBANN 自己的 epoch 比較。
- 應用 [文獻]：DNA promoter 辨識（Noordewier et al. 1991）、蛋白質二級結構（Maclin 1993 的 Chou-Fasman 修正）、化工廠控制（Scott et al. 1992 的 PID 控制器修正；KBANN 1994 只在討論段提到這個應用，沒有把它當主要實驗）。

**限制** [文獻]
- **不凍結**：規則只是初值，反向傳播會把它改掉；論文自己在「限制」一節說，神經學習**忽略初始網路的符號意義**，這種鬆散整合讓訓練可能更難。
- 靠的是**全域梯度**，不是局部規則。
- 規則語言有限：命題、無環、不支援不確定性；拓撲在訓練中不會改變。

**跟 v3 的關係** [推論]
- 最接近「已知結構初始化＋訓練」的前身。差別在 v3 要**凍結**結構、用**局部**規則訓練；KBANN 兩者都不是。
- 「少量資料、規則幫助學習」的結論可以當 v3 B2 的文獻依據，但引用時必須寫明：KBANN 的證據支持「知識有幫助」，**不**支持「凍結＋局部規則也有幫助」。

## 3. Tracr（Lindner 等，DeepMind，2023）

**做法** [文獻]：把用 RASP（Restricted Access Sequence Processing Language）寫的程式，編譯成**標準的、僅解碼器的 transformer 權重**。編譯流程是六步：建計算圖 → 推斷每個 s-op 的值域 → 各自翻譯成 MLP 或注意力區塊 → 分配到層 → 組模型 → 組權重矩陣。
- 用途是**可解釋性研究的標準答案**：編譯出來的模型結構已知，可以拿來評估可解釋性方法、研究 superposition。
- 論文也示範了「壓縮」：用梯度下降只訓練一個投影矩陣，把正交子空間的殘差流壓進更小維度。

**限制** [文獻，原文照引]
- 原文：「RASP and Tracr are limited in terms of expressivity, efficiency and realism compared to real transformer models.」
- 表達能力：RASP 只處理「輸入序列 → 離散輸出序列」；真實語言模型輸出的是機率分佈；RASP 只用二元注意力樣式，本質上限制了能實作的演算法種類。
- 效率：Tracr 為每個變數保留殘差流的正交子空間，即使該變數只用在部分計算；真實模型會重用維度。
- 真實度：層是手寫的參數矩陣，特徵對齊計算基底，因此「看起來很好解釋」有一部分是編譯造成的。
- 原文：「we will likely never compile fully featured language models in Tracr」。

**後續** [未見]：「有研究專門分析微調編譯模型」、「Tracr-Injection 把編譯模組蒸餾進預訓練模型」——**這兩條本文沒有核對到原始論文**，寫進正式文獻回顧前請先補 citation。

**跟 v3 的關係** [推論]
- 「把已知電路直接寫進網路權重」的現代版本，等同 v3 的「手寫已驗證模組」的親戚。
- 差別在目的：Tracr 提供**已知的標準答案**給可解釋性研究，不追求降低成本；v3 的模組是為了**成本與正確性**，而正確性要靠形式化驗證而不是「結構已知」。

## 4. Neural GPU（Kaiser & Sutskever，2015）與其限制

**做法** [文獻]：基於**卷積閘控循環單元**（CGRU）的架構，像 Neural Turing Machine 一樣在計算上通用（Turing-complete），但高度平行、較淺，因此比 NTM 好訓練。訓練技巧是**參數共享放鬆**（parameter sharing relaxation），另外少量 dropout 與梯度雜訊對學習與泛化有很大幫助。

**結果** [文獻，原文照引]
- 在**最多 20 位元**的數字上訓練，測試到 **2000 位元**的輸入時「we see no single error on any inputs we tested」。
- 同一個架構也能學會長二進位加法，以及計數、複製、反轉、重複序列等演算法任務。

**後續限制（Price、Zaremba & Sutskever，2016）** [文獻]
- 作者是 Price、Zaremba、Sutskever（不是只寫 OpenAI）；arXiv:1611.00736。
- 原文：「Neural GPUs that correctly generalize to arbitrarily long numbers still fail to compute the correct answer on highly-symmetric, atypical inputs」。
- 具體例子：在 100 位十進位乘法上幾乎完美的模型，會在 `000000…002 × 000000…002` 這種輸入上算錯，卻能算對 `2 × 2`。作者說這些失敗模式「reminiscent of adversarial examples」。
- 另外，他們用課程學習與加大模型改善了效能，十進位表示下的所有算術運算都能泛化到任意長度（論文說這在之前「surprisingly, has not been possible before」）。

**跟 v3 的關係** [推論]
- 證明梯度訓練**可以**學會精確的二進位乘法，但模型很大、沒有成本考量，而且在對稱、非典型的輸入上會出錯。
- 這正好呼應上一份筆記的結論：32 位元 ALU 用抽樣測試得到 100%，不代表正確；**必須做形式化驗證或對所有輸入窮舉**。

## 5. NALU 與神經算術邏輯模組（Trask 等，2018 起）

**動機** [文獻]：神經網路能學會表示與操作數值資訊，但很少能泛化到訓練時沒見過的數值範圍。

**做法與結果** [文獻]
- 以處理器裡的算術邏輯單元為類比，提出 NALU：把數值表示成線性激活，用學到的閘控制原始算術運算（加減乘除等）。
- 實驗：加了 NALU 的網路能學會追蹤時間、對數字圖片做算術、把數字語言轉成實數、執行程式碼、計數圖片中的物件；在訓練範圍內外都有實質更好的泛化，常常外推數個數量級。

**後續（iNALU，Schlör、Ring & Hotho，2020）** [文獻]
- 原文點出 NALU 的設計缺陷：「the inability to multiply or divide negative input values or training stability issues for deeper networks」。
- iNALU 修正這些問題，在算術精度與收斂上優於原版。
- 「NALM」這個領域名與「目標是對 +、−、×、÷、≤、AND 系統性泛化」是綜述性的說法，**本文沒有核對到定義 NALM 的原始文獻**。

**跟 v3 的關係** [推論]
- 它們學的是**實數上的算術**，不是位元層級的電路，也不考慮硬體成本。
- 在文獻回顧裡的角色是「網路學算術」的另一條路線，用來和 v3 的「位元層級、成本導向」路線區分，不是競爭者。

## 6. 閘消去（gate elimination）

**做法** [文獻]：把輸入變數固定成常數或做仿射代換，證明每次代換至少消掉 k 個閘，重複大約 n 次，得到大約 kn 的下界。這是**下界分析工具**，不是訓練方法。

**代表結果**
- Find、Golovnev、Hirsch、Kulikov（FOCS 2016）：優於 3n 的下界，係數為 3 + 1/86 ≈ 3.0116 [文獻]。期刊版是 *Computational Complexity* 32:13（2023），標題為「Improving 3N Circuit Complexity Lower Bounds」。
- Li & Yang（STOC 2022）：**3.1n − o(n)** [文獻]。
- Mishra & Santhanam（ECCC TR26-260，2026-10-19）：**3.5n − o(n)** [文獻]；但**同號修訂版（2026-11-03）已把下界推到 4n − O(log n)**，並說主要創新是把代換作用在「獨立參數」的空間上，而不是直接作用在輸入變數上。**引用時請用最新的 4n 版，並註明這是預印本。**
- 更早的基準：Iwama & Morizumi（2002）的 5n − o(n)，以及 Lachish & Raz（2001）的 4.5n − o(n) 等，都是這條線的先驅 [文獻，見 FGHK 2023 的參考文獻]。

**限制** [文獻]
- 「這類論證已知無法達到 5n，更不可能證明超線性下界」——這句話的原始出處是 Golovnev、Hirsch、Knop、Kulikov（MFCS 2016）〈On the Limits of Gate Elimination〉。**本文沒有取得該文全文**，只從 FGHK 2023 的引用與二手敘述確認它存在；寫進論文前請補這一篇。
- 目前所有單輸出一般布林電路的下界都還是線性的（係數 3–4n 級），離超線性很遠。

**跟 v3 的關係** [推論]
- 不是訓練方法，而是分析工具。可以借用的想法是「**限制敏感度**」：固定一個變數後函數簡化多少，可以拿來當分配生長預算的啟發式規則。
- 這個借用是**方法論上的類比**，不是把下界結果套到 v3 的任務上；下界講的是「某些函數需要多少閘」，不是「生長演算法該先長哪裡」。

## 7. Forward-Forward（Hinton，2022）

**做法** [文獻]：用兩次前向傳遞取代反向傳播的前向＋反向：一次用正樣本（真實資料），一次用負樣本（可由網路自己產生）。每一層有自己的目標函數：對正樣本有高「好度」、對負樣本有低「好度」。好度可用該層活動的平方和（或用負的平方和，論文兩種都試）。

**優點** [文獻]
- 原文：「If we insert a black box into the forward pass, it is no longer possible to perform backpropagation unless we learn a differentiable model of the black box. … the black box does not change the learning procedure at all for the Forward-Forward Algorithm because there is no need to backpropagate through it.」
- 這對有雜訊、有量化誤差、或非微分的真實硬體特別有意義；論文第 8 節專門討論類比硬體。

**限制** [文獻]
- 原文：「The forward-forward algorithm is somewhat slower than backpropagation and does not generalize quite as well on several of the toy problems investigated in this paper」。
- 實驗規模是「a few million connections」；CIFAR-10 上 FF 的測試錯誤率略高於反向傳播，例如 2 層網路：BP 37%、FF 41–46%（表 1）。

## 8. 局部損失前向梯度（Ren、Kornblith、Liao & Hinton，ICLR 2023）

**做法** [文獻]
- 前向梯度學習計算一個帶雜訊的方向梯度，作為反向傳播的生物可信替代；標準版本會隨參數數量遭遇高變異數（維度詛咒）。
- 他們的主要修改：**把擾動加在激活上而不是權重上**，大幅降低估計量的變異數；再加入**大量局部的貪婪損失函數**（按區塊、按區塊片、按通道群組），每個只涉及少量可學習參數；並提出受 MLPMixer 啟發、較適合局部學習的新架構 **LocalMixer**。
- 他們指出先前方法的問題：那些方法在每個局部模組**內部**仍然依賴反向傳播來學習好幾層。

**結果** [文獻]：在 MNIST 與 CIFAR-10 上匹配反向傳播，在 ImageNet 上顯著優於先前的無反向傳播演算法。

## 9. 對照表：v3 站在哪裡

| 方法 | 結構從哪來 | 訓練方式 | 凍結？ | 考慮硬體成本？ |
|---|---|---|---|---|
| KBANN | 規則 | 全域反向傳播 | 否 | 否 |
| Tracr | 程式編譯 | 原本不訓練（後續研究做微調） | —（結構即編譯結果） | 否 |
| Neural GPU／NALU | 手工設計的架構 | 全域反向傳播 | 否 | 否 |
| 閘消去 | — | 分析工具，不是訓練 | — | 理論上的閘數 |
| Forward-Forward | 一般網路 | 逐層局部目標 | 否 | 間接（適合類比硬體） |
| 局部損失前向梯度 | LocalMixer | 局部損失＋前向梯度 | 否 | 間接 |
| **v3** | 建構生長＋已驗證模組 | 三因子局部規則 | **是** | **是（成本表）** |

## 10. 可以主張與不可以主張的

**可以主張** [推論]
- v3 的組合在這七條路線裡**沒有直接重疊**：KBANN 不凍結、FF 與局部損失不凍結也不談成本、Tracr 不訓練也不談成本、Neural GPU 與 NALU 不談成本。
- 「已知結構有幫助」有 KBANN 的實驗支持（含對初始規則錯誤的穩健性），這是 B2 最接近的文獻依據。
- 「局部目標可行」有 FF 與局部損失前向梯度的實驗支持，但它們的目標是生物可信與硬體友善，不是成本最小化。

**不可以主張** [推論]
- 不能說「凍結結構＋局部規則是新的」——KBANN 之後有大量混合式與知識導向的網路研究，且 FF 與局部損失已經證明不用全域反向傳播也能訓練多層網路。
- 不能說「用已知電路初始化網路」是新的——Tracr 就是編譯器版本，v3 的「手寫已驗證模組」在概念上與它同類。
- 不能把閘消去的下界當成 v3 的效能保證；那是電路大小下界，與訓練成本、準確度、硬體映射都無關。

## 11. 與其他筆記的關係

- `V3_WHY_CONSTRUCTIVE`：那份筆記的「版本 B（實證）」要求同任務、同準確度下比較三類方法的成本分佈；本篇提供「為什麼這個比較沒有被前人做完」的定位。
- `V3_INIT_GROWTH_LITREVIEW`：KBANN 與 Tracr 補上「結構從哪來」的兩個歷史端點（規則 vs. 編譯），與那份筆記的「結構初始化」章節互補。
- `V3_NOTFOUND_HARDNESS`：Neural GPU 在非典型輸入上的失敗，是那份筆記「抽樣測試不等於正確」的具體例證。

## 12. 書目核對狀態

| 文獻 | 核對到什麼程度 | 殘留風險 |
|---|---|---|
| Towell & Shavlik 1994 | 讀了作者網站 PDF 全文（含 §5.9 雜訊實驗與「限制」一節） | 「多餘輸入特徵」與「多餘前項」的區分只有推論 |
| Towell & Shavlik 1993（規則抽取） | 只有 Crossref 書目 | 未讀全文 |
| Towell & Shavlik 1990（AAAI） | 只有 KBANN 1994 的引用與二手來源 | 未取得 AAAI 版 |
| Lindner 等 2023 | arXiv v5 全文（含 §7 Limitations 與附錄 A.2） | 微調／Tracr-Injection 的後續未核對 |
| Kaiser & Sutskever 2015 | arXiv v3 全文與摘要 | 「2000 位元」是 arXiv v3 的數字；ICLR 版可能有異 |
| Price、Zaremba & Sutskever 2016 | arXiv 摘要 | 無 |
| Trask 等 2018 | arXiv 摘要 | 未讀全文；NeurIPS 版另有正式頁碼 |
| Schlör 等 2020 | Crossref DOI（Front. Artif. Intell. 3:71）＋ arXiv 摘要 | 未讀全文 |
| FGHK 2016／2023 | Crossref 書目（FOCS 2016、Comput. Complex. 2023） | 只讀到題目與摘要層級，定理細節未核對 |
| Li & Yang 2022 | Crossref 書目＋FGHK 2023 的引用 | 未讀全文 |
| Mishra & Santhanam 2026 | ECCC TR26-260 原始版與修訂版摘要 | 預印本，未經同儕審查 |
| Golovnev 等 2016（MFCS） | 只透過二手引用知道存在 | **未取得全文**，這是「無法達到 5n」一句的主要風險 |
| Hinton 2022 | arXiv 全文（§1–§4 讀過） | 無 |
| Ren 等 2023 | arXiv 摘要 | 未讀全文 |

## 參考文獻

- Towell, G. G., & Shavlik, J. W. (1994). Knowledge-based artificial neural networks. *Artificial Intelligence*, 70(1–2), 119–165. https://doi.org/10.1016/0004-3702(94)90105-8
- Towell, G. G., & Shavlik, J. W. (1993). Extracting refined rules from knowledge-based neural networks. *Machine Learning*, 13(1), 71–101. https://doi.org/10.1023/A:1022683529158
- Towell, G. G., Shavlik, J. W., & Noordewier, M. O. (1990). Refinement of approximately correct domain theories by knowledge-based neural networks. *Proceedings of AAAI-90*, 861–866.
- Lindner, D., Kramár, J., Farquhar, S., Rahtz, M., McGrath, T., & Mikulik, V. (2023). Tracr: Compiled transformers as a laboratory for interpretability. *NeurIPS 2023*. arXiv:2301.05062. https://arxiv.org/abs/2301.05062
- Kaiser, Ł., & Sutskever, I. (2016). Neural GPUs learn algorithms. *ICLR 2016*. arXiv:1511.08228. https://arxiv.org/abs/1511.08228
- Price, E., Zaremba, W., & Sutskever, I. (2016). Extensions and limitations of the Neural GPU. arXiv:1611.00736. https://arxiv.org/abs/1611.00736
- Trask, A., Hill, F., Reed, S., Rae, J., Dyer, C., & Blunsom, P. (2018). Neural arithmetic logic units. *NeurIPS 2018*. arXiv:1808.00508. https://arxiv.org/abs/1808.00508
- Schlör, D., Ring, M., & Hotho, A. (2020). iNALU: Improved neural arithmetic logic unit. *Frontiers in Artificial Intelligence*, 3, 71. https://doi.org/10.3389/frai.2020.00071
- Find, M. G., Golovnev, A., Hirsch, E. A., & Kulikov, A. S. (2016). A better-than-3n lower bound for the circuit complexity of an explicit function. *FOCS 2016*, 89–98. https://doi.org/10.1109/FOCS.2016.19
- Find, M. G., Golovnev, A., Hirsch, E. A., & Kulikov, A. S. (2023). Improving 3N circuit complexity lower bounds. *Computational Complexity*, 32, 13. https://doi.org/10.1007/s00037-023-00246-9
- Li, J., & Yang, T. (2022). 3.1n − o(n) circuit lower bounds for explicit functions. *STOC 2022*, 1180–1193. https://doi.org/10.1145/3519935.3519976
- Mishra, O. S., & Santhanam, R. (2026). An explicit 4n − O(log n) size lower bound against general Boolean circuits. ECCC TR26-260, revision 1 (2026-11-03). https://eccc.weizmann.ac.il/report/2026/260/
- Golovnev, A., Hirsch, E. A., Knop, A., & Kulikov, A. S. (2016). On the limits of gate elimination. *MFCS 2016*, LIPIcs 58, 46:1–46:13.
- Hinton, G. (2022). The forward-forward algorithm: Some preliminary investigations. arXiv:2212.13345. https://arxiv.org/abs/2212.13345
- Ren, M., Kornblith, S., Liao, R., & Hinton, G. (2023). Scaling forward gradient with local losses. *ICLR 2023*. arXiv:2210.03310. https://arxiv.org/abs/2210.03310
