# Example 3: ordered Cu3Au eigenvectors (Phonopy)

以 `../00.L12_Cu3Au` 的實際 Cu₃Au 結構與既有力常數產生含特徵向量的 `band.yaml`。這是例子一的模態資料輸出版本，不是新材料計算，也不是 UPHO 展開權重輸出。原例子不變。

## 重新產生

在啟用專案虛擬環境後：

```powershell
cd examples/02.L12_Cu3Au_eigenvectors
phonopy -c POSCAR band.conf
python validate.py
```

本次使用專案指定的 Phonopy 2.48.0。`POSCAR` 與 `FORCE_CONSTANTS` 完整複製自例子一，沒有重擬合、對稱化修正或截斷力常數。將兩個輸入檔與 `band.yaml` 保留在本例，方便獨立重現；Phonopy 額外產生的 `phonopy.yaml` 已忽略。

核心設定：

```ini
EIGENVECTORS = .TRUE.
BAND_FORMAT = YAML
```

## 為何不直接沿用例子一的 PRIMITIVE_AXIS？

例子一的設定給 UPHO 使用：FCC 原胞矩陣作用於 `POSCAR_ideal`，用於展開參考。實際有序 Cu₃Au 的晶胞有 4 個原子（3 Cu + 1 Au），不能忽略元素差異縮成單原子 FCC 原胞。因此本例對實際 POSCAR 使用單位原胞矩陣，得到 12 個振動模態。

為保留原來的物理路徑，將 FCC 參考倒晶格分率座標轉成實際晶胞座標。若 P 是原例子的 FCC 原胞矩陣，採列向量慣例：`q_actual = q_FCC @ inverse(P).T`（此處 P 對稱）。

| FCC 參考座標 | 本例實際晶胞座標 |
|---|---|
| (0, 0, 0) | (0, 0, 0) |
| (0, 1/2, 1/2) | (1, 0, 0) |
| (1, 1/2, 1/2) | (0, 1, 1) |
| (1/2, 1/2, 1/2) | (1/2, 1/2, 1/2) |

路徑維持三段，每段 101 點，包含重複端點，合計 303 點。兩個 X 端點間的斷點維持不連線。Γ、X、L 標記沿用 FCC 展開參考位置，不應視為有序簡立方晶胞第一布里淵區的標準命名；本例座標可位於該第一布里淵區之外。

## band.yaml 的資訊

- `lattice`、`reciprocal_lattice`、`points`：晶格、原子位置、元素與質量。
- `phonon[].q-position`：實際四原子晶胞倒晶格的分率座標。
- `phonon[].band[].frequency`：頻率 f，單位 THz；負值是 Phonopy 表示虛頻的慣例。
- `phonon[].band[].eigenvector`：每個模態為 4 個原子 × 3 個笛卡兒分量 × `[實部, 虛部]`。

這是質量加權動力矩陣的正規化特徵向量，並非直接的原子位移；轉為位移模式需考慮質量平方根、Bloch 相位與所選振幅。簡併模態的基底與整體複數相位不唯一，不能逐元素強求不同求解環境的向量完全相同。

`band.yaml` 不直接包含動力矩陣或 UPHO 展開權重。後續若建立物理殘差，仍需透過本例的結構與力常數重建 D(q)，並統一其單位；不能把 THz 數值直接當作角頻率 ω（ω = 2πf）。

## 驗證

`validate.py` 檢查全部 303 個 q 點、每點 12 模態的複數資料維度、有限值、正交性與 `D e = λ e` 殘差，結果寫入 `validation.json`。檢查使用 Phonopy 的單位轉換係數，並保留負特徵值的符號。

本次最大正交誤差約 2.34e-14，最大相對特徵值殘差約 1.63e-11。Γ 附近最小帶符號頻率約 −0.002363 THz，保留來源力常數的結果；這個近零負值本身不足以判定材料具有物理不穩定性，仍需另行檢查收斂與平移和則。

設定及格式參考：[Phonopy setting tags](https://phonopy.github.io/phonopy/setting-tags.html)、[output files](https://phonopy.github.io/phonopy/output-files.html)。
