# UAML Web UI 使用指南

UAML Web UI 為單一 Git checkout 提供瀏覽器操作介面，沿用 CLI 的 Markdown、Vault、Registry、授權及完整性檢查。介面使用繁體中文，操作結果保留原始診斷代碼與 JSON。

## 安裝與啟動

### Windows 批次檔

先將 UAML 安裝到這份專案的 `.venv`，再從專案根目錄開啟 `scripts/windows/`。[Windows 安裝](INSTALL.md#windows-本地安裝)

- 雙擊 `start.bat`，在背景啟動這份 checkout 的 Web UI，並以預設瀏覽器開啟。啟動時會選擇 `127.0.0.1` 上可用的連接埠。
- 雙擊 `stop.bat`，讓同一份 checkout 的背景服務完成處理中的請求後關閉。要取得新的工作階段網址，可先停止再啟動。
- 從專案根目錄執行 `.\scripts\windows\start.bat --no-browser` 可印出完整工作階段網址。

### 從終端機啟動

安裝 Python 3.11 以上與 Git。從 UAML 原始碼目錄執行下列 PowerShell 指令，將 `D:\Projects\MyRepo` 換成要操作的 Git 專案。若已安裝 UAML，可直接使用 `uaml` 指令。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\uaml.exe --repo "D:\Projects\MyRepo" web
```

如果原本使用自訂 Registry，啟動時指定同一個檔案。Registry 應保存在 Repo 與 Vault 之外的本機私有位置。

```powershell
.\.venv\Scripts\uaml.exe --repo "D:\Projects\MyRepo" --registry "D:\Private\UAML\registry.json" web --port 8765
```

開啟終端機印出的完整網址，包含 `#session=…`。預設連接埠是 `8765`，被占用時可指定其他連接埠，或用 `web --port 0` 讓系統挑選。終端機按 `Ctrl+C` 停止服務。要切換 checkout 或 Registry，使用新的啟動參數。macOS 或 Linux 可用 `.venv/bin/uaml` 搭配對應的本機路徑。

## 第一次綁定 Repo 與 Vault

Git checkout 至少要有一次提交。首次設定或重新定位請使用 **Vault 與授權** 頁。

1. 要以自訂路徑建立 Registry 時，選擇 **初始化 Registry**。該私有目錄須尚未建立。已有 Registry 可用 **稽核 Registry 權限** 檢查。
2. 先在檔案管理員建立或確認要使用的 Vault 目錄。首次使用 UAML 時，選擇 **初始化 Vault**。已具有 UAML 身份的 Vault 可直接 **註冊 Vault**，輸入完整的本機目錄路徑。
3. 新專案選擇 **初始化專案**，輸入註冊結果的 Vault ID 和專案名稱。已有 `.uaml/project.yaml` 的 checkout，從 **檢查專案綁定** 開始。
4. 檢查 Repo 文件 `.uaml/project.yaml`、Vault 的反向專案索引及目前工作區。確認相符後選 **授權 Checkout**。Knowledge 預設為關閉，可依需要選唯讀或讀取與寫入。需要取消存取時選 **撤銷 Checkout 授權**。

## 功能位置

| 頁面 | 可操作的項目 |
| --- | --- |
| 總覽 | 查看 Repo、Git 分支、綁定及 Knowledge 授權，查閱本頁工作階段最近的操作 |
| 專案記憶 | 恢復 Project State／Handoff、產生限定大小的交接 JSON、保存 Checkpoint、驗證、預覽或補完中斷的 Checkpoint |
| 知識庫 | 以關鍵字、OS、架構、元件版本及狀態搜尋，依 UUID 讀取，匯入 Markdown，審閱近似筆記，準備與套用修訂，建立雙向替代關聯 |
| Vault 與授權 | 檢查綁定，初始化或稽核 Registry，初始化、註冊或重新定位 Vault，比較副本並選定權威，初始化專案，授權或撤銷 checkout |
| 工具與維護 | 診斷 Git 與 Registry，預檢 GitHub Clone 或本機複製，預覽與套用 Git 位元組規則，建立 Codex／Claude Code 手動入口或選用原生短引用，準備、審閱及套用獨立 Fork |

### 保存並讀回記憶

在文字編輯器修改並保存 Repo 內的 `docs/memory/PROJECT-STATE.md` 和 `docs/memory/HANDOFF.md`，保留現有的 YAML frontmatter。接著從 **專案記憶** 執行 **保存 Checkpoint**。透過 **恢復記憶** 核對來源路徑、SHA-256、Git 證據及保存內容。要交給 Agent 時，可改用 **產生交接摘要**，然後展開 **顯示原始 JSON** 並複製結果。

### 使用知識庫

搜尋和讀取需要 Knowledge 唯讀或讀寫授權。匯入、修訂及替代需要讀寫授權。匯入時輸入已有 UAML frontmatter 的本機 Markdown 完整路徑，範例見[雛形安裝與試用](INSTALL.md#共用技術知識)。版本篩選須同時填寫元件名稱。要找到已淘汰的筆記，可明確選擇 `deprecated` 或 `superseded` 狀態。

匯入回傳完全重複時，使用既有的筆記 ID。若回傳近似候選，先查看候選與 `review_hash`，確認可以獨立保存後再用 **保留近似筆記**。要更新既有筆記，先選 **準備修訂提案**，核對差異後再套用提案。要用另一筆既有筆記取代舊筆記，準備替代計畫時填寫兩個 ID 及替代理由，然後核對雙方適用性與驗證證據。

### 審閱及確認變更

任何寫入都需要在確認視窗核對表單值、Repo 與 Registry，包含建立私有提案。修復、修訂、替代、Fork、Agent 入口與 Git 位元組規則等套用操作，還會在後端核對預覽結果的 SHA-256。完成預覽後可用結果下方的連結開啟下一個表單，帶入原計畫或交易的識別值。比較 Vault 副本後，選定權威時要維持同一個 Knowledge 比較範圍。若同一項資料已改變，按照診斷重新預覽或審閱。大型差異若被截斷，請按照結果中的完整本機檔案路徑核對後再套用。

## 排除問題

| 現象 | 處理方法 |
| --- | --- |
| 網頁無法開啟或工作階段失效 | 使用批次檔時先執行 `stop.bat`，再以 `start.bat` 開啟新工作階段。使用 CLI 時，從終端機開啟目前服務印出的完整網址。 |
| 找不到有效綁定 | 從 **診斷工作區** 檢查 Git、路徑與 Registry，再從 **檢查專案綁定** 檢查 Vault 是否已註冊或移動。 |
| Knowledge 存取被拒 | 重新核對目前 checkout 與 Vault，再依操作需要選擇唯讀或讀寫授權。 |
| 快照過時或完整性待核對 | 對照目前 Git 與磁碟上的 Markdown。確認內容後再保存 Checkpoint。 |
| 有未完成的交易 | 保留原本的日誌、計畫與標記。用診斷中的 snapshot、交易或計畫 ID 開啟原來的修復或審閱流程。 |
| 預覽雜湊不符 | 回到該操作的預覽或審閱，核對最新資料後再套用。 |

服務只監聽本機的 `127.0.0.1`，頁面與資源都由本機提供。請把啟動網址留在自己使用的終端機及瀏覽器。頁面會從網址列移除工作階段金鑰，並保存在該分頁的工作階段以便重載。重載或關閉分頁會清除表單、結果與近期操作，寫入的 Markdown、Registry 及交易會保存到磁碟。使用指南中的遷移預檢只提供檢查結果，Git 複製、Commit、Push 與 Agent 接手仍由使用者執行。詳細步驟見[遷移指南](MIGRATION-GUIDE.md)與[Agent 接管指南](AGENT-GUIDE.md)。
