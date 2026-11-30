# UPHO × PINN：8 頁、10 分鐘學術簡報

依 `../UPHO_PINN_10min_draft.md` 製作，使用 python-pptx。輸出在本資料夾，不覆蓋既有 v007 簡報。

## 交付物與修改入口

- `UPHO_PINN_Presentation.pptx`：16:9 可編輯文字、原生表格及原生流程箭頭；科研圖片直接嵌入原始檔案。
- `UPHO_PINN_Presentation.pdf`：從實際 PPTX 渲染的 8 頁圖片式 PDF，文字不可選取。
- `preview/slide-01.png` 至 `slide-08.png`：逐頁渲染；`contact-sheet.png`：總覽。
- `build_presentation.py`：建置與自動檢查入口。
- `content.json`：投影片內容、資產路徑、講者資訊、建議秒數。
- `theme.json`：顏色、字型、畫布與預設字級。
- `layouts.py`：八種版面與原生元件位置。
- `render_preview.mjs`、`export_pdf.py`：渲染實際 PPTX、封裝 PDF。
- `quality_report.json`：頁數、備註、尺寸、資產雜湊與自動檢查結果。

講者備註直接讀取 Markdown 的八段 HTML 註解，保留其中全部文字與原有配圖建議。每頁另附建議配時，沿用原稿合計 10 分鐘的安排。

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

- 確認恰好 8 頁，建議配時合計 600 秒。
- 重新讀取 PPTX，確認八段原稿備註完整保留。
- 檢查元件邊界、非預期重疊與中文字型換行估算。
- 以等比例方式放置原圖，並核對內嵌原始位元組。
- 渲染八頁逐頁檢視，修正第 7 頁原先過長的底部文案。
- 主標題 32–34 pt，正文與圖說 18–24 pt；頁碼與頁尾為 10 pt。
- PDF 8 頁，另用 Poppler 檢視輸出。沒有在 Microsoft PowerPoint 本機放映環境中檢查；不同軟體的字型替代仍可能影響換行。

PPTX/PDF 沿用上層 Git 忽略規則；本資料夾另忽略預覽產物與 Python 快取。

## 數學銜接更新

本次只修改第 1、3、4、7、8 頁；第 2、5、6 頁的 slide XML 與渲染像素均與修改前一致。封面移除進度報告卡片並補系所，第三頁圖說依標點分行。第 4、7、8 頁分別加入特徵值方程、彈簧微分方程及候選聲子殘差損失，使用可編輯原生文字與 Cambria Math 字型。

Markdown 與 Speaker Notes 保留符號定義、諧振近似、正規化與單位假設，區分 THz 頻率 f 和角頻率 ω。候選損失尚未實作驗證，需動力矩陣資訊；矩陣完整已知時優先直接求解。已檢視修改頁面的實際 PPTX 渲染，無溢出、遮擋或圖片比例問題。
