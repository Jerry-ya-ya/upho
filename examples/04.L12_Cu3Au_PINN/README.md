# L1₂ Cu₃Au 的 Rayleigh PINN

在專案根目錄執行 `.venv\Scripts\python.exe examples/04.L12_Cu3Au_PINN/train.py`。本次使用 NumPy 2.5.5、SciPy 1.18.1、Matplotlib 3.11.2、Phonopy 2.48.0、PyYAML 6.0.3。重跑會覆寫本目錄的模型、指標、表格及圖檔。

從相鄰的 02.L12_Cu3Au_eigenvectors 讀取 POSCAR、FORCE_CONSTANTS 與 band.yaml。只取第一段 q=(s,0,0)，s=0.10 至 0.35，間距 0.01，Mode 3 依頻率排序從 1 起算。偶數百分位與右端點共 14 點計算物理損失，其中 0.10、0.22、0.35 的 Phonopy 向量用於分支辨識。其餘 12 點只作內插測試。程式先用全段參考解檢查單位和矩陣慣例，最佳化不使用測試點或頻率標籤。

輸入 x=2(s−0.10)/0.25−1。單隱層 16 個 tanh 單元輸出 12 個實部與 12 個虛部，合併後正規化為 e。A 為 D 除以訓練點中最大的 Frobenius 範數。最小化

    mean_train ||Ae − (e†Ae)e||² + mean_anchor (1 − |e_ref†e|²)

第二項不受整體相位影響。固定種子 42，先用五個方向的中央差分檢查梯度，再以 L-BFGS-B 訓練。本次達 3000 次上限，未達最佳化器停止容差。

推論用當地完整矩陣算 λ=e†De，再以 Phonopy 轉換因子乘 sign(λ)√|λ| 得 THz。這個測試評估模態內插，不代表能省去建構 D 或比直接對角化快。

- model.npz 保存 params、s、modes。載入後以 forward(params, np.column_stack((x, np.ones_like(x))))[0] 取得模態。
- comparison.csv 中 train、anchor 為 0/1，MAC 為 |e_ref†e|²，相對殘差為 ||De−λe||₂/||D||F。
- metrics.json 記錄訓練狀態及測試指標。comparison.png 下圖為保留點的有號頻率誤差，1 THz = 10⁶ MHz。
