# UPHO × PINN：9 頁主簡報與兩頁比對附錄

第 10 頁使用 ablation/errors.png 比較三種方法。兩頁附錄皆由 append_la.py 讀取 Markdown 產生。

第 9、10 頁接在初步測試與比對之後，Reference 排在第 11 頁，不計入原 600 秒。建置程式在原九頁檢查後呼叫 append_la.py，讀取 Markdown 最後的附錄和 examples/04.L12_Cu3Au_PINN 的比較資料。左圖沿用第 5 頁原圖，青線和 12 點可在 PowerPoint 編輯。重新產生基底頻譜時若改動軸範圍或版面，須重新核對 SVG 刻度。下方原九頁的紀錄描述主簡報。

依 `../UPHO_PINN_10min_draft.md` 製作，使用 python-pptx。輸出在本資料夾，不覆蓋既有 v007 簡報。

## 交付物與修改入口

- `UPHO_PINN_Presentation.pptx`：16:9 可編輯文字、原生表格及原生流程箭頭；科研圖片直接嵌入原始檔案。
- `UPHO_PINN_Presentation.pdf`：從實際 PPTX 渲染的 9 頁圖片式 PDF，文字不可選取。
- `preview/slide-01.png` 至 `slide-09.png`：逐頁渲染；`contact-sheet.png`：總覽。
- `build_presentation.py`：建置與自動檢查入口。
- `content.json`：投影片內容、資產路徑、講者資訊、建議秒數。
- `theme.json`：顏色、字型、畫布與預設字級。
- `layouts.py`：九種版面與原生元件位置。
- `render_preview.mjs`、`export_pdf.py`：渲染實際 PPTX、封裝 PDF。
- `quality_report.json`：頁數、備註、尺寸、資產雜湊與自動檢查結果。

講者備註直接讀取 Markdown 的九段 HTML 註解，保留其中全部文字與原有配圖建議。每頁另附建議配時，沿用原稿合計 10 分鐘的安排。

| 頁 | 主題 | 建議秒數 |
|---|---|---:|
| 1 | 封面 | 30 |
| 2 | 研究動機 | 60 |
| 3 | 晶體與聲子 | 75 |
| 4 | UPHO 流程 | 90 |
| 5 | Cu–Au 復現案例 | 75 |
| 6 | 無序頻譜 | 90 |
| 7 | PINN 聯想 | 90 |
| 8 | 結論 | 90 |
| 合計 | | 600 |

講者與指導老師資料均依 `../UPHO_PINN_10min_draft.md`：鄭兆崴；嚴健彰老師（輔仁大學數學系）、林哲民老師（國立臺灣科技大學材料科學與工程系）。

## 素材與內容邊界

全部必要素材均已找到，沒有缺圖占位。結構圖保留三種晶格的完整原圖，圖說指出中央 FCC；未重繪或裁切。雙原子鏈與色散圖明確標為教學示意。兩個比較案例與第 6 頁直接使用對應 `examples/*/png/sf_gamma.png`。`../assets/PINN/result.png` 的 Spring response 和 Training history 都完整保留。建置時比對 PPTX 內嵌圖片與來源的位元組，確保原圖沒有被修改。

第 5 頁是定性比較，不將兩張圖的橫軸視為逐點相同，也未增加量化性能結論。第 6 頁區分顯示增強、連續強度輪廓與可靠模態辨識。第 7 頁說明資料與物理約束的概念連結，不宣稱彈簧與聲子頻譜是同一數學問題。PINN／PIKAN 整合與材料篩選效益均保留為待驗證構想。

## 重建

一般 Python 環境：

```powershell
python -m pip install -r ppt/UPHO_PINN/requirements.txt
python ppt/UPHO_PINN/build_presentation.py
```

只產生 PPTX 不需要 Node 或 Artifact Tool。預設使用 Windows 的 Microsoft JhengHei（微軟正黑體）；在其他系統需安裝相應字型，或修改 `theme.json` 並以 `CJK_FONT_PATH` 指向檢查用字型。

本機 Codex 隨附 runtime 可用於預覽與 PDF：

```powershell
$env:ARTIFACT_NODE_MODULES = '<bundled runtime>/dependencies/node/node_modules'
$env:ARTIFACT_PYTHON = '<bundled runtime>/dependencies/python/python.exe'
& $env:ARTIFACT_PYTHON ppt/UPHO_PINN/build_presentation.py --render
```

`render_preview.mjs` 以 Artifact Tool 匯入 python-pptx 的輸出，只作渲染，不重新匯出或取代原始 PPTX。若其他環境沒有此工具，可使用 PowerPoint 或 LibreOffice 匯出 PDF，再逐頁檢視；本次已成功產生預覽與 PDF。

## 品質檢查

- 確認恰好 9 頁，建議配時合計 600 秒。
- 重新讀取 PPTX，確認九段原稿備註完整保留。
- 檢查元件邊界、非預期重疊與中文字型換行估算。
- 以等比例方式放置原圖，並核對內嵌原始位元組。
- 渲染九頁逐頁檢視，修正第 7 頁原先過長的底部文案。
- 主標題 32–34 pt，正文與圖說 18–24 pt；頁碼與頁尾為 10 pt。
- PDF 9 頁，另用 Poppler 檢視輸出。沒有在 Microsoft PowerPoint 本機放映環境中檢查；不同軟體的字型替代仍可能影響換行。

PPTX/PDF 沿用上層 Git 忽略規則；本資料夾另忽略預覽產物與 Python 快取。

## 數學銜接更新

本次只修改第 1、3、4、7、9 頁；第 2、5、6 頁的 slide XML 與渲染像素均與修改前一致。封面移除進度報告卡片並補系所，第三頁圖說依標點分行。第 4、7、9 頁分別加入特徵值方程、彈簧微分方程及候選聲子殘差損失，使用可編輯原生文字與 Cambria Math 字型。

Markdown 與 Speaker Notes 保留符號定義、諧振近似、正規化與單位假設，區分 THz 頻率 f 和角頻率 ω。候選損失尚未實作驗證，需動力矩陣資訊；矩陣完整已知時優先直接求解。已檢視修改頁面的實際 PPTX 渲染，無溢出、遮擋或圖片比例問題。

## 2026-12-09 素材更新

保留原八頁次序並新增第九頁 Reference（不另占主講配時）。第二頁使用 assets/lab 兩張原圖並標示使用者指定來源；第三頁嵌入 assets/sim 的兩個完整 86 幀 GIF 與視覺化網站來源。封面補講者系籍並對齊老師姓名。第七頁使用最新 PINN/result.png，備註指出預測尚未貼合觀測。第四、五、六、八頁除了總頁數更新之外，投影片 XML 與備註均保持一致。

PPTX 保留動畫原檔；PNG 預覽及 PDF 僅顯示靜態畫面。未在本機 PowerPoint 放映模式測試 GIF 播放。
