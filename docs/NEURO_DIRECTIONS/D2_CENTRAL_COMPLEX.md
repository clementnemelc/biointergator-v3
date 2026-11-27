---
type: 證據彙整
purpose: 中央複合體（導航與路徑積分）解決了什麼工程問題、它的核心為什麼難以套進 v3 的閾值網路建構、以及現在該做與不該做什麼？
summary: |
  中央複合體是昆蟲「走完一條彎曲的外出路線後直線回家」的迴路；它的功能指標很明確（回家誤差），而且已經有解剖上對應到具體神經元的模型與後續工作。
  但它的核心是環形吸引子（ring attractor），需要連續的動態與積分，這和 v3 以真值表／離散閾值網路為主的建構方法不相容；所以這份筆記的結論是「值得知道、現在不要動手」。
  草稿引用的 Stone 等 2017 本文沒有核對到；已核對的替代入口是 Turner-Evans & Jayaraman 2016 的綜述與 Okubo 等 2020 的風向羅盤網路。
status: active
date: 2026-11-24
cites: ["[[D1_MUSHROOM_BODY]]", "[[D3_MOTION_T4T5]]"]
---

# D2 中央複合體：導航與路徑積分

> 來源：2026-11-24 的整理，內容出自使用者提供的新方向草稿。
> 標記：**[文獻]** 文獻明確支持｜**[推論]** 由文獻推得｜**[未見]** 本次檢索範圍內未見。

## 0. 一句話

中央複合體解的是一個**有明確指標**的工程問題（在沒有 GPS 的情況下，靠路徑積分回到起點），但它靠的是**連續動態的環形吸引子**；這和 v3 以離散閾值網路、真值表為主的建構方式之間有一道方法論上的鴻溝。值得知道，但短期內不要當主線。

## 1. 功能與指標

- **功能** [推論]：昆蟲在複雜的外出路線後能直線回家，靠的是路徑積分（path integration）——把每一步的方向與距離累積成一個「目前位置」的內部估計，再配合轉向指令。
- **功能指標** [推論]：**回家的誤差**（走多遠才回到家、離家多遠停下），這是機器人學既有的評估方式，不需要另訂標準。
- **量化方式**：給定一段外出路徑，比較「模型估計的回家方向」與「真實的回家方向」，以及累積誤差隨時間的成長。

## 2. 文獻狀態（草稿的引用需要修正）

- 草稿引用的 **Stone 等（2017, Current Biology）**：**本文沒有核對到這篇的書目**。用標題與作者檢索時，Crossref 回傳的是同領域的其他文章，不是這篇。
- **已核對、可以當入口的替代文獻** [文獻]：
  - Turner-Evans, D. B., & Jayaraman, V. (2016). The insect central complex. *Current Biology*, 26(11), R453–R457. https://doi.org/10.1016/j.cub.2016.04.006（綜述，適合當第一讀）
  - Okubo, T. S., Patella, P., D'Alessandro, I., & Wilson, R. I. (2020). A neural network for wind-guided compass navigation. *Neuron*, 107(5), 924–940.e18. https://doi.org/10.1016/j.neuron.2020.06.022（風向羅盤的網路模型）
  - Matheson, A. M. M., Lanz, A. J., Medina, A. M., Licata, A. M., Currier, T. A., Syed, M. H., & Nagel, K. I. (2022). A neural circuit for wind-guided olfactory navigation. *Nature Communications*, 13, 4613. https://doi.org/10.1038/s41467-022-32247-7
- **[未見]** 「解決了 50 多年的老問題」這個說法、以及「2024 年有人用 Stone 的模型在神經型態硬體上做導航」——兩者都沒有核對到原始出處。

## 3. 為什麼不建議現在動手

**[推論]** 三個技術理由：

1. **核心是環形吸引子**：路徑積分需要一個「位置」變數持續被積分，這在神經上是靠一群神經元的活動在山丘狀的吸引子景觀上移動來實現。這是**連續動態系統**，不是離散真值表。
2. **和 v3 的建構方法不相容**：v3 的生長規則是「候選單元 → 打分 → 凍結」，處理的是離散閾值函數；把連續積分器拆成離散單元會失真，而保留連續性又超出目前的方法範圍。
3. **指標需要長時間模擬**：回家誤差是要跑整條路徑才會出現的數字，不能用單一輸入的靜態分類來評估；這和目前以真值表為主的實驗流程不同。

## 4. 如果將來要做，最小可行的切入點

**[推論]** 不是重做中央複合體，而是**借用它的其中一個子計算**：

- 候選：**風向羅盤**（把風向與體軸方向的關係轉成轉向指令）。這是 Okubo 等 2020 的模型裡相對獨立的一塊，輸入輸出可以用離散的角度區間表示。
- 做法：把「角度 → 轉向」寫成小型的閾值網路，用 `docs/V3_GROWTH_RULES.md` 的規則生長，量測「角度誤差 vs 神經元數」。
- 這樣就從「連續路徑積分」縮小成「離散角度映射」，才可能接上現有方法。

## 5. 引用狀態

| 項目 | 狀態 |
|---|---|
| Turner-Evans & Jayaraman 2016 | [文獻] Crossref 書目已核對 |
| Okubo 等 2020 | [文獻] Crossref 書目已核對 |
| Matheson 等 2022 | [文獻] Crossref 書目已核對 |
| Stone 等 2017 | **[未見]** 未核對到 |
| 2024 神經型態硬體導航 | **[未見]** |
| 「50 多年的老問題」 | **[未見]** |

## 參考文獻

- Matheson, A. M. M., Lanz, A. J., Medina, A. M., Licata, A. M., Currier, T. A., Syed, M. H., & Nagel, K. I. (2022). A neural circuit for wind-guided olfactory navigation. *Nature Communications*, 13, 4613. https://doi.org/10.1038/s41467-022-32247-7
- Okubo, T. S., Patella, P., D'Alessandro, I., & Wilson, R. I. (2020). A neural network for wind-guided compass navigation. *Neuron*, 107(5), 924–940.e18. https://doi.org/10.1016/j.neuron.2020.06.022
- Turner-Evans, D. B., & Jayaraman, V. (2016). The insect central complex. *Current Biology*, 26(11), R453–R457. https://doi.org/10.1016/j.cub.2016.04.006
