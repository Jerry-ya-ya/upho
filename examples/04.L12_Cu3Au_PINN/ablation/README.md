# Cu₃Au Γ–X Mode 3 消融實驗

在專案根目錄使用原實驗的環境執行

```powershell
$env:OPENBLAS_NUM_THREADS='1'
.venv\Scripts\python.exe examples/04.L12_Cu3Au_PINN/ablation.py
.venv\Scripts\python.exe examples/04.L12_Cu3Au_PINN/plot_ablation.py
```

第一步重建 runs.csv 和 predictions.csv，第二步產生 summary.csv 和 errors.png。沿用 train.py 讀取 02 的 Phonopy 資料。已知數量指不同 q 點的第三支複數向量數。固定測試 s=0.11,0.13,…,0.33。其餘 14 點依 runs.csv 的 anchors 欄逐組擴充標籤。每個數量只有一種取點方式。

- Spline 依相鄰已知向量內積對齊相位，逐分量做 SciPy 預設 not-a-knot 插值並正規化。兩點退化為直線，三點為拋物線。
- MLP 與 PINN 使用相同初值（42–46）、網路及最佳化設定。MLP 將物理項置零，僅用已知向量的平均 1−MAC。PINN 額外用固定 14 點的動態矩陣計算殘差。
- 三者均以測試點的完整 D 和瑞利商換算頻率。每次先對 12 點計算頻率 RMSE 與平均 1−MAC，再跨種子取最小值、中位數、最大值。陰影未涵蓋取點方式的不確定性。

3 個標籤時種子 42 重現原結果 0.174923 MHz，五次中位數 3.41487 MHz。25 次 PINN 和 14 次 MLP 達 3000 次上限，另 11 次 MLP 達停止容差。結果只比較固定預算下的內插，無法證明增加標籤導致精度下降或推論加速。
