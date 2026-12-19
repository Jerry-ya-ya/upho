# Example 4: disordered Cu0.75Au0.25 eigenvectors

以例子二 `../01.A1_Cu0.75Au0.25` 的結構與既有力常數，輸出含複數特徵向量的 Phonopy `band.yaml`。未改動原例子或重算力常數，這不是新的材料計算，也不是 UPHO 展開權重。

## 重現

啟用專案虛擬環境後：

```powershell
cd examples/03.A1_Cu0.75Au0.25_eigenvectors
$env:OMP_NUM_THREADS = '2'
$env:OPENBLAS_NUM_THREADS = '2'
phonopy -c POSCAR band.conf
python validate.py
```

本次版本為 Phonopy 2.48.0。`POSCAR`、`POSCAR_ideal`、`FORCE_CONSTANTS` 與例子二逐位元組一致。實際晶胞含 81 Cu + 27 Au，共 108 原子；現有力常數為 108 × 108 原子區塊，因此使用 `DIM = 1 1 1`，不能再額外擴成 3 × 3 × 3。

```ini
PRIMITIVE_AXES = 1 0 0 0 1 0 0 0 1
EIGENVECTORS = .TRUE.
BAND_FORMAT = YAML
```

## 保留例子二的物理路徑

原例子 `PRIMITIVE_AXIS = AUTO` 與 `BAND = AUTO` 是根據理想 FCC 參考結構建立展開路徑。直接對實際無序晶胞執行 AUTO 會得到不同路徑。本例從原有 `band.hdf5` 的 `paths` 擷取六段端點，固定寫入 `band.conf`，因此重新產生不需要該 HDF5 檔。

FCC 原胞相對 108 原子晶胞的矩陣為 `P = [[0,1,1],[1,0,1],[1,1,0]]/6`。依本專案座標慣例，以 `q_actual = q_reference @ inverse(P)` 換算（此處矩陣對稱）。原參考與轉換後的端點保存在 `path_reference.json`。

保留 Γ–X、X–U、K–Γ、Γ–L、L–W、W–X 六段，每段 51 點，共 306 點（含重複端點）。各段明確分隔，不在 U 與 K 之間插點。標籤是 FCC 展開參考的名稱，不是實際 P1 無序晶胞第一布里淵區的高對稱點名稱。

## 輸出內容與大小

- 每個 q 點 324 個模態（3 × 108），合計 99,144 組模態。
- 每組 `eigenvector` 為 108 原子 × 3 笛卡兒分量 × `[實部, 虛部]`。
- `frequency` 是 THz 的普通頻率 f，負號是 Phonopy 表示虛頻的慣例；角頻率為 ω = 2πf，代入物理方程時必須統一單位。
- 特徵向量是質量加權動力矩陣的正規化模態；轉為原子位移仍需質量平方根、Bloch 相位與振幅。簡併模態基底與整體相位不唯一。
- `band.yaml` 不直接包含 D(q) 或 UPHO 展開權重；D(q) 可由本例結構與力常數重新建立。

本次 `band.yaml` 大小為 1,794,218,936 bytes（約 1.79 GB），保留在本機並加入本資料夾的 Git 忽略清單；`phonopy.yaml` 亦忽略。設定、輸入與驗證程式可納入版本控制。不要用一般編輯器或一次性 YAML 全檔解析來開啟此大型檔案。

## 驗證

`validate.py` 逐 q 點解析，避免把整份 YAML 載入記憶體。檢查全部路徑座標、324 模態的有限值與維度、正交性及 `D e = λ e` 相對殘差；將實際誤差與最小帶符號頻率寫入 `validation.json`。檢查使用 Phonopy 單位轉換係數，保留負特徵值符號，不裁切負頻率。負頻率的物理解釋需另行檢查收斂與平移和則，不能僅據數值大小宣稱穩定或不穩定。

格式參考：[Phonopy setting tags](https://phonopy.github.io/phonopy/setting-tags.html)、[output files](https://phonopy.github.io/phonopy/output-files.html)。
