# IChing Master Offline

IChing Master Offline 是一套以 Windows 原生桌面體驗為優先的離線易經軟體。MVP 不依賴雲端 API、不依賴 LLM，改以規則引擎、經典資料、流派模板與可追溯的起卦流程完成問卦、解卦、查經與紀錄保存。

## 專案特色

- 原生桌面技術：Python 3.12 + PySide6 + Qt Widgets
- 完全離線：SQLite + FTS5，本機即可查詢與解卦
- 可追溯：保留起卦方法、六次銅錢結果、動爻與變卦
- 多流派：內建經典本義、義理派、古占派，支援單一、對照、綜合模式
- 產品化 UI：側邊欄導航、卡片式閱讀、六爻視覺元件、設定與診斷頁
- 可交付：pytest 測試、PowerShell 腳本、PyInstaller 打包配置

## 核心功能

- 首頁主控台：最近紀錄、收藏、資料庫狀態、今日一句、快速入口
- 問卦流程：輸入問題、選問題類型、選起卦法、自動起卦或手動指定
- 解卦結果：老師式摘要、原文、白話、流派說明、對照模式、匯出
- 經典查詢：64 卦查詢、FTS5 全文搜尋、詳情檢視與高亮
- 紀錄與收藏：重新開啟問卦、補記備註、刪除、收藏、轉存文字
- 設定與診斷：預設流派、字級、亮暗主題、診斷匯出、資料庫檢查

## 技術選型理由

- `PySide6 + Qt Widgets`
  - 符合 Windows 桌面優先、非 WebView、非瀏覽器殼的要求。
  - Widgets 對表單、閱讀、分欄版面、工具列與狀態列成熟穩定。
- `SQLite + FTS5`
  - 可離線、可內嵌、易部署；全文搜尋足夠支援原文與白話檢索。
- `規則引擎 + 流派模板`
  - 避免 MVP 引入 LLM 的複雜性，同時確保解卦可測試、可追溯、可維護。
- `PyInstaller`
  - 可打包為 Windows 可執行目錄，不要求終端使用者安裝 Python。

## 開發環境

- Windows 10/11
- Python 3.12
- PowerShell 7 或 Windows PowerShell 5.1

安裝相依：

```powershell
python -m pip install -r requirements-dev.txt
```

## 啟動方式

先建立或更新資料庫與 seed：

```powershell
./scripts/seed.ps1
```

啟動桌面程式：

```powershell
./scripts/dev.ps1
```

或直接：

```powershell
python -m app.main
```

## 測試方式

```powershell
./scripts/test.ps1
```

UI smoke：

```powershell
./scripts/smoke.ps1
```

## 打包方式

```powershell
./scripts/build.ps1
```

打包輸出位於 `dist/IChingMasterOffline/`。

## 專案結構

```text
docs/                產品、架構、規則、測試與部署文件
data/                seed、匯入、匯出資料
scripts/             開發、測試、smoke、seed、build 腳本
src/app/             啟動、bootstrap、容器
src/application/     use case、DTO、presenter
src/domain/          業務模型、enum、起卦與解卦規則、流派
src/infrastructure/  SQLite、repository、匯出、設定、日誌
src/ui/              主視窗、頁面、元件、樣式、資源
tests/               單元、整合、UI smoke
```

## 已知限制

- 64 卦資料完整度採「可運行優先」策略：全部卦象、卦辭、爻辭結構皆已建好，部分傳文與白話摘要仍以待補標記呈現。
- 列印友善版先輸出 HTML 檔，不直接串接 Windows 印表機列印流程。
- App 圖示已在 UI 資源中提供 SVG 版；若需 Windows `.ico` 細緻圖示，可在後續補上多尺寸圖檔。

## 下一步

- 補完更多公有領域原文與傳文
- 加入更多流派與規則配置
- 增加更細的問卦追問流程與敏感議題提醒
- 補強 Windows 安裝包與數位簽章流程

