# Changelog

## [Unreleased]

目前版本為 `0.1.0.dev0`，提供 CLI 與選用的本機 Web UI。以下按提交日期（Asia/Taipei）由新到舊排列，同日依 Git 歷史由新到舊。下一版的工作與正式驗收見 [ROADMAP](docs/planning/ROADMAP.md)。

截至 2026-12-01，GitHub main 的 83 筆提交包含 80 個不同的路線圖版本，從 `roadmap.md` 到 `ROADMAP.MD`。原文以編號、狀態文字與里程碑表格記錄進度，沒有 Markdown 勾選框。以下將 19 輪 75 項及其他 8 筆提交逐筆列出。每個「驗收」只涵蓋該筆記錄的結果；歷史測試數採當時版本，平台限制與正式情境另見[驗收計畫](docs/verification/ACCEPTANCE-TESTS.md)。

### 2026-12-02

- [x] **新增本機 Web UI。**
  - [x] 提供 35 個專案記憶、知識庫、Vault 授權及維護操作，沿用 CLI 的授權、診斷與預覽雜湊檢查。[Web UI 使用指南](docs/guides/WEB-UI.md)
  - [x] 以合成 Repo、Vault 和 Registry 驗證瀏覽器中的恢復、保存確認、知識搜尋與讀取，以及 Git 規則預覽及套用。

- [x] **完成 M8 的開發版封裝預檢。**
  - [x] 對 `aeb95f3` 四組 GitHub Actions 均取得 `DISTRIBUTION_VERIFIED`、離線安裝與 390 項測試紀錄。Windows 各 385 項通過、5 項跳過，Ubuntu 各 379 項通過、11 項跳過。[封裝雜湊與紀錄](docs/verification/RELEASE-CHECKLIST.md#開發版封裝預檢2026-12-02)

### 2026-12-01

- [x] **完成 MVP 與首版文件的發布審核。**
  - [x] 14 項功能需求均對應正式驗收，審核記錄已列出 T01、T02、T16 的缺口及影響，並核對安裝、接管、Binding、遷移、安全及故障排除指南。[發布審核](docs/verification/RELEASE-CHECKLIST.md#mvp-與首版文件審核2026-12-01)

- [x] **M7 Windows 11 與跨機證據盤點。**
  - [x] Windows 11 的 T03／M1／M2 有獨立執行紀錄。逐一核對 16 項正式驗收，13 項有通過證據，T01、T02、T16 的部分證據、暫緩和環境限制在原待辦追蹤。[正式驗收盤點](docs/verification/ACCEPTANCE-TESTS.md#windows-與跨機證據盤點2026-12-01)

- [x] **T16 子項完成本機改名、Remote 變更與合成 Fork。**
  - [x] 三項測試核對原識別與未授權拒讀，獨立 Fork 取得新識別。真實 GitHub Fork 保留在 ROADMAP。[本機證據](docs/verification/ACCEPTANCE-TESTS.md#t16-本機改名及-fork-準備2026-12-01)

- [x] **M5 跨專案知識、搜尋與去重。**
  - [x] 六項補充測試通過，涵蓋獨立 read grant、損壞／超限、掃描中及最後一篇後的目錄變動。T09 證實中文、精確版本及否定條件保留，T08 由已授權的另一專案進行真實 Codex 查詢並核對環境、來源及 SHA-256。

- [x] **M4 State、Handoff 與 Git 實況核對。**
  - [x] 11 項精簡恢復測試通過。從長 Handoff 辨識當前任務、Blockers 與下一步，逐份對照來源 SHA-256、checkpoint snapshot 和目前 Git HEAD。T10 與 T14 涵蓋過時或缺失，T01 的 Windows 10 CLI 對話另有端到端證據。

- [x] **M3 並行寫入、checkpoint 與安全復原。**
  - 既有私有目錄採唯讀權限稽核，新私有目錄受限建立。斷電及儲存裝置故障仍待獨立測量。[安全及復原範圍](docs/design/SECURITY-AND-RISKS.md#多檔-checkpoint-與復原)
  - [x] 八項補充測試核對原文備份、暫存檔身分、Windows 檔案佔用／唯讀、待完成交易續做、私有 journal 及並行提案。五個實際程序終止點及人工編輯保護另有 T11 證據。

- [x] **M2 Registry、可攜 Binding 與 checkout 授權。**
  - [x] Windows 11 build 26200 ARM64、Python 3.13.17、Git 2.56.1.windows.1 的九項實測通過。涵蓋子目錄解析、搬遷、兩種 CLI 輸出、多候選、錯 ID、撤權及未核准／獨立 Fork 的來源 Vault 拒讀。[Windows 11 執行紀錄](https://github.com/Zimkjdv/universal-agent-memory-lite/actions/runs/46682792353/job/142768478967)

- [x] **M1 Windows 安全路徑、Git 觀察與 Schema。**
  - 超過 260 字元的路徑先確認 Windows 長路徑設定，再在合成 Repo 啟用 Git 的本地 longpaths 選項。內容變更會改變指紋，診斷保留原路徑。
  - [x] Windows 11 build 26200 ARM64、Python 3.12.10、Git 2.56.1.windows.1 共 18 項測試通過。涵蓋超過 260 字元的中文路徑、實際 junction、worktree、無 HEAD／detached HEAD、Unicode、壞格式和未知 Schema 的降級。[Windows 11 執行紀錄](https://github.com/Zimkjdv/universal-agent-memory-lite/actions/runs/46681906670/job/142765269422)

- [x] **M0 規格、Schema、威脅模型與測試 fixtures。**
  - [x] D01–D13 已逐項核對採用範圍、延後與實機待驗事項。決策入口可追溯到相關規格及驗收。[D01–D13 規格審核](docs/planning/DECISIONS.md#d01d13-規格審核2026-12-01)

- [x] **T14 壞格式與缺檔降級。**
  - [x] 三種故障透過全部三個 CLI 入口核對診斷及可讀來源，並確認唯讀前後內容一致。三項相關測試通過。

- [x] **T13 最小依賴及手動 Markdown 降級。**
  - [x] 乾淨 venv 離線安裝、`pip check`、Binding／保存／恢復示範及人工 Markdown 降級通過。

- [x] **T12 安全與非侵入。**
  - [x] 核對規範與工作樹保留、合成憑證拒絕、不可信筆記唯讀、越界連結、真實 ACL、活鎖及衝突保護。13 項通過。

- [x] **T11 中斷 checkpoint 的復原。**
  - [x] 五個真實程序終止點的原快照、備份、診斷和修復均已複驗。另驗證人工編輯保護及已完成 journal 的續做，三項測試通過。

- [x] **T10 過時記憶與現況證據。**
  - [x] 完成實際 CLI 恢復與精確版本查詢，核對目前 Git／檔案和已保存證據的差異。十項相關測試通過。

- [x] **T09 中英文與並行去重。**
  - [x] 精確、近似、中英文、版本、否定條件及並行去重均經測試，並核對 ID、筆記數和保留的內容。12 項通過。

- [x] **T07 Vault 缺失、拒讀與副本衝突。**
  - [x] 六類異常均有明確診斷，含真實 Windows DACL 拒讀與副本比較前後快照。八項相關測試通過。

- [x] **T06 Vault 搬遷。**
  - [x] 真實移動合成 Vault 並用 CLI 重新定位後，保存快照、可攜 IDs、checkout grant 與 Vault bytes 一致。兩項相關測試通過。

- [x] **T05 自動 Binding。**
  - [x] 不同深度子目錄均自動解析同一組 IDs，無需輸入 Vault 路徑，唯讀前後檔案一致。兩項相關測試通過。

- [x] **T04 本地 Repository 恢復。**
  - [x] 保留未推送 commit、staged／unstaged／untracked 成果及 snapshot。遠端新鮮度明示未知，操作前後 SHA-256 一致。兩項相關測試通過。

- [x] **對齊新手指南、CLI 命令與接管驗收紀錄。**
  - README 串起安裝、綁定、授權、保存、恢復及撤權，並連到 Codex CLI、Windows 11 遷移和暫緩的雙向接管證據。修正試用範例的虛擬環境執行檔。
  - [x] 53 條命令範例與 32 個本地連結完成核對。全新安裝實測兩種撤權路徑、可讀的 Repository 記憶及對應診斷。

- [x] **讓精簡恢復與驗證共用 Markdown 章節辨識。**
  - 兩條入口共用二級標題、反引號及波浪號 fence 的辨識。驗證仍要求必填章節唯一且有內容，精簡恢復仍依優先順序與 UTF-8 預算選取摘要。
  - [x] 同一份 Handoff 的回歸測試涵蓋中文、空白與重複章節、不同長度的 fence 及區塊內假標題，並核對兩條入口的輸出。恢復、驗證、格式、遷移及效能共 59 項測試通過。

- [x] **改善頂層 CLI 說明與筆記新增結果。**
  - `uaml --help` 為 12 個入口附上用途，並以兩條範例示範全域參數位置。文字模式的 `knowledge add` 新增成功或回傳既有筆記時會顯示 `Knowledge ID`。
  - [x] 複製輸出的 ID 可用 `knowledge get` 查回同一篇筆記。61 項 CLI、Knowledge、去重／提案及發行套件測試通過，涵蓋 help 範例、重複新增、JSON 欄位與退出碼。

- [x] **對齊 `repair` 和 `project fork` 的預覽與套用參數。**
  - 未指定 `--apply` 時，`--expect-plan` 回報 `COMMAND_INVALID`、退出碼 1，包含明確傳入空值的情況。命令說明也標示參數依賴。
  - [x] 兩條 CLI 路徑都核對唯讀預覽、錯誤 hash 拒絕、有效 hash 套用，以及中斷後續做與重複檢查的行為。Repair、Fork 和 checkpoint 程序中斷共 36 項測試通過。

- [x] **T03：從 GitHub 到第二個 Windows 環境的恢復。**
  - [x] 從 Windows 10 推送合成 checkpoint，並在全新的 Windows 11 ARM64 runner Clone、另行取得 Vault、重新註冊授權及驗證。四檔 SHA-256、Project／Vault／Memory ID 和 snapshot 全數吻合。[Windows 11 執行紀錄](https://github.com/Zimkjdv/universal-agent-memory-lite/actions/runs/46671280879/job/142726867177)

- [x] **T08／T15：真實 Codex CLI 的跨專案知識與效能驗收。**
  - [x] T08：新 Codex CLI 對話從另一個已核准專案唯讀取得 verified 筆記，核對來源、Windows／x86_64／Python 3.12.10 條件及 SHA-256。78 個檔案的內容與集合一致。
  - [x] T15：三段獨立對話量測普通問答、精簡恢復及知識搜尋。普通對話零次呼叫 UAML，恢復輸出為 9,990 bytes，搜尋超限時回報 `SCAN_LIMIT`。記錄讀取、耗時、輸出與 token。[驗收紀錄](docs/verification/ACCEPTANCE-TESTS.md#真實-codex-cli-與跨機前置驗證2026-12-01)

- [x] **修正 Vault 註冊與搬遷成功後的文字輸出。**
  - CLI 依操作類型顯示 Vault 候選副本路徑和選定狀態，解決更新 Registry 後把副本誤當成相似筆記而觸發的 `KeyError: 'id'`。
  - [x] Binding、知識去重／提案及副本比較共 81 項測試通過。驗收涵蓋文字和 JSON 的首次註冊、加入第二副本、實際搬遷及退出碼，並核對回傳結果與磁碟 Registry 一致。錯誤 Vault ID 會回報 `VAULT_ID_MISMATCH` 且 Registry bytes 相同。相似筆記仍可在文字介面辨識 ID 和分數。

- [x] **第 19 輪・6｜M8：驗證 wheel 宣告的全部入口** · [c75db5e](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/c75db5e5ba0e0a213dddbca22045988c0d7ce80d)
  - 離線安裝前逐一核對 wheel 入口名稱、大小寫及目標與專案宣告，並拒絕額外入口群組或繼承預設值。
  - [x] 驗收：11 項測試通過，實際建置的 wheel 和 sdist 均通過稽核。

- [x] **第 19 輪・5｜M5：偵測 Knowledge 掃描中的目錄替換** · [7ec0dcb](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/7ec0dcb503b00548b5532872dd55c2bc2cc16f1b)
  - Knowledge 目錄在掃描期間被替換或修改時，停止掃描並捨棄已收集結果，避免混用目錄的內容。
  - [x] 驗收：71 項測試通過。

- [x] **第 19 輪・4｜M7：遷移預檢核對完整 checkout attributes 證據** · [096ba72](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/096ba7205665acc24abbf66ddfc55fc4738acd33)
  - GitHub 遷移預檢檢查 NUL 分隔的 checkout attributes 回應完整性與唯一性，區分證據缺漏及實際轉換設定。
  - [x] 驗收：27 項通過、0 項跳過。

- [x] **第 19 輪・3｜M1／M4：偵測 Git 觀察中的狀態改變** · [e432bfd](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/e432bfd02fd51f07f93399435842fec30e6d2f6a)
  - Git 回報可用指紋前會再比對 porcelain 狀態。即使 HEAD 相同，工作樹或索引狀態變動也回報 GIT_CHANGED_DURING_OBSERVATION。
  - [x] 驗收：53 項通過、2 項跳過。

- [x] **第 19 輪・2｜M2／M3：專案初始化持有 Registry 選擇鎖** · [92057ab](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/92057ab49fa7701fa76827831636261fe1a5d3d7)
  - project init 在 Repo 與 Vault 鎖內持有同一 Registry 的修改鎖，避免綁定與首份 checkpoint 寫入途中切換 Vault。
  - [x] 驗收：61 項通過、2 項跳過。

- [x] **第 19 輪・1｜M3：覆寫及發布驗證讀取前核對檔案描述元** · [b6b615a](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/b6b615a936c3eb1680c422e57309b2975040c337)
  - 覆寫及發布驗證在讀取前後核對檔案描述元與路徑身份、大小及時間戳；替換或變動時停止。
  - [x] 驗收：69 項通過、4 項跳過。

- [x] **第 18 輪・6｜M8：驗證 wheel 發布身分與相容性標記** · [a146e6c](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/a146e6c5c8cb8deb139db82bcf43b72b30f78a05)
  - 離線安裝前確認 wheel 檔名與 metadata 目錄屬於同一個專案版本，且 WHEEL 宣告預期的 py3-none-any 及純 Python 安裝方式。
  - [x] 驗收：10 項測試通過，實際 wheel 與 sdist 皆通過稽核。

- [x] **第 18 輪・5｜M6：原生 Agent 入口驗證 Markdown 註解邊界** · [621e4b5](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/621e4b50a2bcd7c1be0be4037fc8bcfc10824dd2)
  - 原生入口預覽拒絕順序錯亂或互相重疊的註解分隔符，並將 fenced code 內的示範字元與正文分開處理。
  - [x] 驗收：34 項適配測試通過。

- [x] **第 18 輪・4｜M2／M5：Knowledge 回傳前重新核對讀取授權** · [989fe1a](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/989fe1a718e964d182eb96f60a3403a561987f94)
  - Knowledge get/search 在輸出內容前重新核對讀取權限、已選 Vault 與版本收據，若讀取中撤銷授權或切換 Vault 即捨棄結果。
  - [x] 驗收：50 項測試通過，包含大型搜尋的 I/O 預算。

- [x] **第 18 輪・3｜M7：權限稽核保留完整性與目錄邊界** · [2e95b09](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/2e95b0938f04bfa820967c4676b648f943d8748b)
  - 唯讀權限稽核計入超出上限的連結或不符合類型的目錄，並核對已列舉的 artifact 目錄身份，再稽核目錄及子項。
  - [x] 驗收：14 項案例中 13 項通過、1 項 POSIX 案例跳過。

- [x] **第 18 輪・2｜M1／M4：偵測 Git 指紋讀取期間的檔案變動** · [d57e018](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/d57e018d9011670a36d3364b22878e2747440315)
  - Git 指紋核對開啟的檔案與觀察到的 worktree 路徑，遇身份或內容變動時保留狀態及診斷。
  - [x] 驗收：52 項案例，2 項 POSIX 案例跳過，其餘通過。

- [x] **第 18 輪・1｜M3：驗證待發布暫存檔的身份與內容** · [d304363](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/d304363e8b289c90ea756ed4d08f6f02907c428b)
  - 儲存發布前核對同目錄暫存檔的檔案身份與雜湊。若暫存路徑已換成其他檔案，停止發布且保留該檔。
  - [x] 驗收：17 項儲存測試通過，相關整合測試 53 項通過、4 項跳過。

- [x] **保留離線安裝測試逾時前的進度** · [96f09f1](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/96f09f1c98bbd1ae3467a8b8639ed340ffd11cd4)
  - 完整離線安裝測試使用獨立的 15 分鐘上限。若逾時，驗證器會保留最後一段測試進度。
  - [x] 驗收：提交內的發布測試核對 unittest 收到 -v 及 900 秒時限。

- [x] **第 17 輪・6｜M8：驗證 wheel RECORD 的完整性** · [ddec2f8](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/ddec2f873ea838f0fc7056a3dc0419d538c9db55)
  - 發布驗證在離線安裝前核對 wheel RECORD 的完整清單與每個檔案的雜湊和大小。支援 SHA-256、SHA-384 與 SHA-512。
  - [x] 驗收：9 項發布測試通過，實際建置的 wheel 與 sdist 均通過稽核。

- [x] **第 17 輪・5｜M5：統一 Knowledge 適用環境的 Unicode 比對** · [1767664](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/1767664e1685b43456fa5361c092515fca6ab3cb)
  - Knowledge 去重與搜尋共用 Unicode 正規化與大小寫折疊。版本與條件保留精確差異，既有筆記維持原文。
  - [x] 驗收：48 項測試通過。

- [x] **第 17 輪・4｜M4：保留精簡復原的來源證據** · [79dd9bd](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/79dd9bd8d3ba3bdb104884c8f694abdd78ade557)
  - 最小 8 KiB 的復原輸出先保留來源及 Git 證據，並在預算內附上診斷與省略統計。
  - [x] 驗收：35 項測試通過。

- [x] **第 17 輪・3｜M3／M7：權限稽核確認 Registry 與 artifacts 的檔案類型** · [65d06d8](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/65d06d8f05fc03ac286edb32e2646828a960d38c)
  - 權限稽核以實際檔案類型確認私有儲存配置。錯置為目錄的 Registry、特殊檔與連結會標記為未驗證。
  - [x] 驗收：12 項案例中 11 項通過、1 項 POSIX 案例跳過。

- [x] **第 17 輪・2｜M1／M4：保留 Git 路徑並明確降級無效編碼** · [0bd5f84](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/0bd5f84d7634d3d796ad7043f223f63c8a36907c)
  - Git 根路徑只去除輸出換行。若狀態含無效 UTF-8 檔名，保留狀態顯示並回報無法建立指紋，以免讀取其他路徑。
  - [x] 驗收：35 項案例中 33 項通過、2 項 POSIX 案例跳過。

- [x] **第 17 輪・1｜M3：原子發布完整寫入鎖** · [c52cf20](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/c52cf209d1c5c676c113859251a84172108dc4dd)
  - 寫入鎖先在同目錄寫妥並同步擁有者資料，再原子發布。準備失敗時清理暫存檔。
  - [x] 驗收：33 項案例中 32 項通過、1 項 POSIX 案例跳過。

- [x] **第 16 輪・6｜M5：Knowledge 搜尋的 Unicode 等價比對** · [43f3dd1](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/43f3dd11c037e15c3fdd71a88cc1dc608ca2eb43)
  - 文字、OS、架構及元件名稱比對支援 Unicode 等價表示。搜尋不改寫原始筆記或版本，無有效搜尋詞時在掃描前回報錯誤。
  - [x] 驗收：42 項測試通過。

- [x] **第 16 輪・5｜M1／M4：Git 觀察期間核對參照** · [0c13cf7](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/0c13cf73cef3dc231693c73a2ae3f6149f1960ac)
  - Git 觀察完成後重驗 HEAD、分支及 upstream 名稱。發現變動時停止保存，恢復則保留可核對的記憶並回報降級。
  - [x] 驗收：79 項案例中 78 項通過、1 項 POSIX 案例跳過。

- [x] **第 16 輪・4｜M2／M5：Knowledge 發布與 Vault 選擇序列化** · [79c7e7c](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/79c7e7cab5c79bb44068509cf10f257c1a5bf73e)
  - 新增、提案套用與替代發布在 Repo、Vault 鎖之外持有 Registry 修改鎖，避免其他合作程序在發布期間改變同一 Registry 的 Vault 選擇。
  - [x] 驗收：94 項案例中 92 項通過、2 項 POSIX 案例跳過。

- [x] **第 16 輪・3｜M2：明確撤銷 checkout 授權** · [d4dbba6](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/d4dbba689614b14e6fdca2d535990b04087daf0c)
  - 新增 project untrust，撤銷目前 checkout 在指定 Registry 的 Vault 與 Knowledge 授權。重複執行為唯讀結果，Repo 記憶與其他 checkout 的授權保留。
  - [x] 驗收：69 項案例中 67 項通過、2 項 POSIX 案例跳過。

- [x] **第 16 輪・2｜M1／M7：拒絕 Windows 保留裝置路徑** · [3c1ff59](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/3c1ff59755f8d3461652c7e409ae790f4bcac815)
  - 可攜路徑在所有平台檢查 Windows 裝置名稱，涵蓋含副檔名、上標數字和 console 別名。
  - [x] 驗收：45 項測試通過。

- [x] **第 16 輪・1｜M3：覆寫前核對目標檔案身份** · [5d0bdcd](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/5d0bdcd436b14ff830d7eef15f93a0ff4b771f85)
  - 準備覆寫前及發布前核對目標檔案身份與原始 hash。遇到連結或新替換的檔案時保留現有內容。
  - [x] 驗收：58 項案例中 56 項通過、2 項 POSIX 案例跳過。

- [x] **第 15 輪・6｜M8：離線安裝驗證使用固定套件副本** · [8c8ec54](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/8c8ec545fd5e3db5b7c61958781b5ecf02aff272)
  - 先建立受限大小的 wheel 與 sdist 暫存副本，內容核對、安裝及回報 hash 使用相同副本。測試結束後再次核對檔案。
  - [x] 驗收：本機完整驗證共 344 項案例，341 項通過、3 項 POSIX 案例跳過。

- [x] **第 15 輪・5｜M2／M5：Knowledge 副本比較的交易一致性** · [3296616](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/3296616f83d8549250e0289083fb07c73335a65b)
  - Knowledge 副本比較拒絕待完成交易，並確認掃描期間的收據沒有變動。選定副本仍可依原計畫補完後重新比較。
  - [x] 驗收：50 項測試通過。

- [x] **第 15 輪・4｜M4／T14：Git 觀察失敗時保留已保存記憶** · [74bb3f7](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/74bb3f779c3eb9614ae3bd6e44c385ef19ef4628)
  - recover 和精簡恢復在 Git 工作樹觀察失敗時保留 hash 核對通過的記憶，回報 Git 診斷與未確認的提交關係。移機預檢要求當前 Git 觀察。
  - [x] 驗收：62 項測試通過。

- [x] **第 15 輪・3｜M6：Agent 適配入口的路徑邊界** · [84a0e73](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/84a0e7388d52f97d55f4ab00d7a7fed666dcccf6)
  - 手動入口與原生引用拒絕連結或轉向的 .uaml/adapters 路徑，原生備份目錄與鎖也採用一般路徑檢查。
  - [x] 驗收：32 項測試通過。

- [x] **第 15 輪・2｜M3：建立目標已存在時拒絕讀取** · [ca9ed9e](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/ca9ed9e01246252ddf143e3b468f96556d3bc0b0)
  - 只建立模式遇到既有檔案或連結時直接回報衝突。競態中出現的目標仍由原子發布步驟保護。
  - [x] 驗收：52 項案例中 49 項通過、3 項 POSIX 案例跳過。

- [x] **第 15 輪・1｜M3：合作鎖清理的檔案身份核對** · [c1470af](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/c1470af6831991bf468b1661881262498e9aa793)
  - 清理前核對鎖檔仍為原本建立的一般檔案，再以有界讀取比對 token。身份改變或出現連結時保留檔案。
  - [x] 驗收：11 項測試通過。

- [x] **第 14 輪・6｜M8：發布套件的原始內容核對** · [415e397](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/415e397bef64e19a6c93792a0ebba37d04d67066)
  - 核對 wheel 模組與 sdist 來源檔的原始 bytes，並拒絕預期外的套件檔案與非標準封裝路徑。sdist 排除 docs/memory 專案記憶。
  - [x] 驗收：實際 sdist 排除合成記憶檔，離線 wheel 示範及完整 333 項案例中 330 項通過、3 項 POSIX 案例跳過。

- [x] **第 14 輪・5｜M1／M4：Windows 大量 Git 變更的指紋檢查** · [381947b](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/381947b67e1c0acf7aaeecd3a14cf8c77aa1fe11)
  - 將 index 查詢拆成 Windows 可處理的命令列批次，保留 Git 原有路徑與 stage 的排序。超過 2,048 個變更路徑時保留變更清單，內容指紋標為未確認。
  - [x] 驗收：62 項案例中 61 項通過、1 項 POSIX 案例跳過。

- [x] **第 14 輪・4｜M2／M3：初始化衝突的預先檢查** · [8770333](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/8770333050800657ff0d597612479bdf06aedbe0)
  - project init 在持有 Repo 與 Vault 鎖時，再核對選定 Vault、身份檔原文及全部目標。如果互動期間出現現有工作或 Vault 身份變動，停止在發布 manifest 和反向索引之前。
  - [x] 驗收：68 項案例中 66 項通過、2 項 POSIX 案例跳過。

- [x] **第 14 輪・3｜M2／M5：Knowledge 寫入與授權變更的並行控制** · [582519f](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/582519f81422fbe6b1cab2edb67ea0e1e219f7f3)
  - Knowledge 新增和提案套用先取得 Repo 鎖，再取得 Vault 鎖，與知識替代一致。發布期間，同 checkout 的 trust、checkpoint 與 Fork 等合作操作會回報衝突。
  - [x] 驗收：59 項測試通過。

- [x] **第 14 輪・2｜M3：私有計畫與 journal 路徑** · [b64f3ea](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/b64f3eacb2c615e4a8d714d85b0cb1ca72fd01fd)
  - Registry home 及私有計畫、payload、journal 的讀取會拒絕轉向目錄與多重硬連結。移機預檢也使用相同檢查。CLI 保留明確設定的路徑供檢查。
  - [x] 驗收：88 項案例中 86 項通過、2 項 POSIX 案例跳過。

- [x] **第 14 輪・1｜M2／M5：Vault 身份與交易檔路徑** · [3e78aa1](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/3e78aa19e39db6271ffe6ca08c257ffa3496af5d)
  - 已註冊 Vault 根目錄改成連結時要求重新定位。身份檔、Vault 合作鎖、Knowledge 待完成標記及完成收據都拒絕連結路徑。知識替代在發布前檢查收據路徑。
  - [x] 驗收：85 項相關測試通過。

- [x] **第 13 輪・3｜M7／T03：移機預檢使用一致的記憶證據** · [8dce259](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/8dce259aac27fc9159ced907e4404dc9d6612dc7)
  - 移機預檢的檔案 hash、內容檢查及 Git 比較取自同一次恢復。回傳前重驗四個記憶文件及 pending checkpoint，偵測到變動時要求重驗。
  - [x] 驗收：65 項相關測試通過。

- [x] **第 13 輪・2｜M1／T14：JSON／YAML 的 Unicode 和巢狀格式檢查** · [77b5227](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/77b5227bcccd4fad0af4d13e1ff5a1bacc7bf456)
  - 拒絕鍵或值中的孤立代理碼位，並限制 JSON／YAML 容器深度。格式不合法時回報 MEMORY_CORRUPT，恢復仍保留有效的來源。
  - [x] 驗收：102 項相關測試通過，checkpoint 與 repair 的 22 項補驗通過。

- [x] **第 13 輪・1｜M1／M3／M4：Repo 記憶檔案邊界** · [0180496](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/018049677228fa53978270ba31f17a31f9937c45)
  - Repo 的 Manifest、State、Handoff、checkpoint、合作鎖與移機規則路徑在存取前檢查一般檔案及父目錄。工具會拒絕轉向與多重硬連結，即使目標仍在同一 Repo。待完成標記與舊版 Git 目錄內標記也檢查檔案類型。
  - [x] 驗收：127 項相關測試通過。

- [x] **第 12 輪・3｜M2／M3：Fork 切換身份前驗證完整性** · [25552fe](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/25552fed4fd6a6041d58b978580aa5b6de173c82)
  - 切換 manifest 前重驗三個新記憶檔、目標 Vault 身份與反向索引。切換後再核對整組資料，兩個階段發現改動都回報衝突並保留人工編輯及原計畫。
  - [x] 驗收：63 項相關測試通過，包含切換前後的競態及原計畫續做。

- [x] **第 12 輪・2｜M2：Vault 反向索引檔案邊界** · [4646a2e](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/4646a2e5ab9ecceb88779f14325563d568482ed0)
  - 讀取與建立 PROJECT.md 前檢查 Vault 內父目錄及檔案，拒絕連結、reparse point、多重硬連結與非一般檔案。授權、初始化、副本、Fork 及驗證共用這項限制。
  - [x] 驗收：87 項相關測試通過，驗證重讀路徑補驗 5 項通過。

- [x] **第 12 輪・1｜M3／M5：寫入前檢查 Knowledge 目錄容量** · [967ade2](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/967ade2b283c088f36e105d7ba53d11692b5534d)
  - 新增、提案與知識替代在準備或寫入前核對目錄項與總 bytes 上限。超出時回報 KNOWLEDGE_CAPACITY，保留原 catalog。替代交易逐步檢查兩份 payload 的發布順序，避免中間狀態無法掃描。
  - [x] 驗收：87 項相關測試通過。

- [x] **第 11 輪・3｜M7／T03：移機預檢使用一致的 Git 基準** · [1b57ad3](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/1b57ad3b28befa099828a5179515d6b787ccb7c0)
  - 以開始時觀察的提交核對記憶檔、已提交規則和本機 upstream。回傳前再次核對 Git 參照，發現移動時要求重驗。
  - [x] 驗收：相關 31 項案例中 30 項通過、1 項 POSIX 案例跳過。

- [x] **第 11 輪・2｜M3／T11：checkpoint 完成前核對整組檔案** · [203c098](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/203c098541174b8dbc39a013ecbfcf1cd9cc9ef8)
  - checkpoint 和 repair 在 journal 標記完成前重驗 Binding、State、Handoff 與 checkpoint。若較早發布的檔案已被其他程序改寫，保留人工修改、原 journal 與待完成標記，並回報衝突。
  - [x] 驗收：相關套件 88 項案例中 85 項通過、3 項 POSIX 案例跳過。加入鎖內檢查後再驗證 3 項受影響案例，全數通過。

- [x] **第 11 輪・1｜M2／M4／M5：共用 checkout 授權快照** · [f7449d9](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/f7449d95cdcc4880abe2db38345011edccff5f47)
  - Knowledge 授權、副本比較與恢復沿用 Resolver 驗證的同一份 checkout manifest。匯入在鎖內重新核對 project 與 Vault，副本選擇使用鎖內實際比較的 project 身份。
  - [x] 驗收：71 項相關測試通過。

- [x] **第 10 輪・3｜M1／M4：Git 工作樹指紋的讀取邊界** · [26c5e49](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/26c5e49240fe74ff630a5dd1ddec3a2ea99f3774)
  - 指紋只讀取一般檔案，並拒絕連結、reparse point、非一般檔案與轉向的父目錄。Git 仍列出變更，內容指紋標為未確認。
  - 每次內容讀取使用單檔上限和總剩餘預算中較小的值。只多取一個判定 byte，超限即停止。
  - [x] 驗收：乾淨離線 wheel 安裝與示範通過，本機完整 292 項案例中 289 項通過、3 項 POSIX 案例跳過。

- [x] **第 10 輪・2｜M2：Vault 身份與版面配置一致性** · [2b22a5f](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/2b22a5f703760e4b08dd14772d72d795776734c0)
  - 解析 Vault layout 與核對身份 hash 使用同一份原文。核准中途若身份檔的原始 bytes 有變化，停止授權。此檢查也適用於副本比較。
  - [x] 驗收：81 項相關測試通過。

- [x] **第 10 輪・1｜M2／M5：Knowledge 筆記檔案邊界** · [6d5a7cf](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/6d5a7cf1f885325421db2522402ca20f4fb44b5c)
  - 單篇讀取、匯入比對與目錄掃描在開啟筆記前拒絕 symlink、多重硬連結、Windows reparse point 及非一般檔案。掃描回報不完整，並保留其他可安全讀取的結果。
  - [x] 驗收：81 項相關測試通過。

### 2026-11-21

- [x] **逐項還原 fixture 權限，保留繼承的 ACE** · [9a605e0](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/9a605e0b981b38c6cc59b23e8cbbc6e3f052ab8c)
  - 補正 Windows CI 測試輔助函式：保存臨時 Git 目錄與每個子項的 owner／DACL，逐項直接還原，避免自動繼承加入父目錄授權；新增舊式明確 ACL 的重現案例，逐項核對完整權限及檔案內容。
  - [x] 驗收：本機 6 項位置測試通過，含兩項真實 Windows DACL 案例；測試核對各子項完整權限與 Git 檔案內容，當時套件共 285 案例。

- [x] **第一次修正 Windows 測試 fixture 的 DACL 還原** · [de22bb2](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/de22bb2bc9beecc20d8f6f16bed346a4325fbc72)
  - [x] 驗收：本機 6 項位置測試通過；同型 ACL 的 hosted Windows 案例仍失敗，後續補正在同日 9a605e0。

- [x] **第 9 輪・3｜M3／M6：checkpoint 與唯讀 Git 目錄相容** · [8c71e9c](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/8c71e9c0c882ca68a25aa6dd8a4eb957b1cab0bd)
  - 新 checkpoint 將暫時標記寫入專案 .uaml/checkpoint-pending.json，成功後清除；保留原 journal／payload 及 worktree 隔離。
  - 既有 Git 目錄內的標記繼續由原交易修復；兩個位置同時存在標記時回報 CHECKPOINT_MARKER_CONFLICT，供人工核對。
  - [x] 驗收：離線 wheel 示範及完整 284 項案例驗證，282 項通過、2 項 POSIX 案例跳過。

- [x] **第 9 輪・2｜M3／M5：知識提案套用的安全重試** · [af86be3](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/af86be3cec309fb5b0beb83cba0492c034d0706a)
  - 同一提案重試時，核對目前筆記等於完整 after payload，並以原 before hash 還原審閱時的目錄證據。確認後回報 KNOWLEDGE_ALREADY_APPLIED，保留原 revision 與備份。
  - write grant、計畫／payload hash、checkout／Vault 及其他知識的變更仍會檢查。
  - [x] 驗收：65 項相關測試通過，包含 6 項新增案例及 CLI 重複套用。

- [x] **第 9 輪・1｜M2／M5：Knowledge 目錄連結的授權範圍** · [d534a4e](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/d534a4ef7bb70e72f3636ab1cb871624883f04b5)
  - 知識讀寫與明確副本比較會先檢查 Knowledge 根目錄及其 Vault 內父目錄。junction、symlink、其他 reparse point 或一般檔案會回報 UNSAFE_PATH，阻擋被轉向的筆記內容讀取。
  - [x] 驗收：58 項相關測試通過，含 4 項新增案例。

- [x] **第 8 輪・3｜M3：寫入前的大小檢查** · [f1672f5](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/f1672f55f84c5880692da31d589cba5877de475b)
  - 安全寫入先確認 UTF-8 bytes 未超過 256 KiB，再建立目錄、備份與暫存檔，超限時保留原目標。
  - checkpoint 與知識替代先檢查新增 metadata 後的文件大小，通過後才建立私人 payload；恰好達到上限的內容仍可讀寫。
  - [x] 驗收：乾淨離線 wheel 環境的示範通過，完整 269 項案例中 267 項通過、2 項 POSIX 案例跳過。

- [x] **第 8 輪・2｜M1／T14：YAML／JSON 格式錯誤降級** · [1f9ca52](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/1f9ca5257b9cd1db92fd5e2ca39d83d82df85257)
  - YAML 日期與時間保留字串，手動省略 timestamp 引號後仍可保存。JSON／YAML 拒絕 NaN、Infinity 及指數溢位等非有限數值，回報 MEMORY_CORRUPT。
  - [x] 驗收：63 項相關測試通過，包含 4 項新增回歸案例。

- [x] **第 8 輪・1｜M3／M4：恢復期間的快照一致性** · [4808a4a](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/4808a4ae3fb6fd372cd6b963446316bd9da86936)
  - recover 在回傳前重新核對 Manifest、checkpoint 與已讀取來源的 hash。讀取期間有變更時回報 MEMORY_CHANGED_DURING_READ，清除本次來源結果，供下一次恢復重新取得。
  - validate 的章節與完整性檢查使用同一份已恢復正文，確保檢查結果對應回報的來源 hash。
  - [x] 驗收：61 項相關測試通過，包含 5 項新增回歸案例。

### 2026-11-14

- [x] **第 7 輪・3｜M3／T11：程序終止後的 checkpoint 修復驗證** · [4c0d635](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/4c0d6352875f157de19b55519f2ed06d7d32aa2c)
  - 實際終止 checkpoint 子程序，驗證五個公布階段的診斷、前後檔案 hash、鎖防護與原快照補完。安裝指南補上已終止程序的遺留鎖處理方式。
  - [x] 驗收：Windows 10 完整套件共 255 項案例，253 項通過，2 項 POSIX 專屬案例跳過。

- [x] **第 7 輪・2｜M3／M7：Windows 檔案佔用與權限診斷** · [683d33e](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/683d33e8c581e433be545f9eebeb681b6b8c0f36)
  - 恢復與安全寫入可辨識 Windows 分享／鎖定衝突 `FILE_IN_USE`，實際權限拒絕保留讀寫方向。檔案釋放後可使用既有 repair 完成待處理 checkpoint。
  - [x] 驗收：三項原生 Windows 案例涵蓋佔用的替換、唯讀目標與排他讀取，48 項相關測試全部通過。

- [x] **第 7 輪・1｜M6／T01：真實 Codex 新對話恢復** · [4fa3bdd](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/4fa3bdd6ff5c7fd8f2e0935ca2b00613cb92e4d9)
  - [x] 驗收：Windows 10 上兩次獨立 Codex CLI 對話透過限於 fixture 的本機 MCP 工具保存及恢復同一 snapshot，辨識工作、阻礙與下一步；恢復前後檔案雜湊一致。[對話與來源 SHA-256](docs/verification/ACCEPTANCE-TESTS.md#t01-真實-codex-cli-新對話2026-11-14)

- [x] **第 6 輪・3｜M4／M5／T15：大型資料效能與讀取邊界驗證** · [228f308](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/228f30845696faee1cef40ef0234b174b60fa965)
  - 知識搜尋在讀取時就套用 16 MiB 預算，並計入格式錯誤的筆記。超出時最多多讀一個判定用 byte 並回報 `SCAN_LIMIT`。
  - 加入可重現的 T15 合成資料測試，記錄讀取量、輸出、耗時與資料完整性。
  - [x] 驗收：從 sdist 建置並離線安裝 wheel 後，示範通過，251 項案例中 249 項通過、2 項 POSIX 案例跳過。

- [x] **第 6 輪・2｜M3／T12：私有交易資料權限** · [2313e44](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/2313e44d9c8e7578c9dd60c63c65093b5bce1bbc)
  - checkpoint journal、原文備份、Fork／知識計畫與原生入口備份使用受限目錄，寫入正文前先驗證暫存檔的權限。
  - 遇到權限風險或無法核對時停止寫入。Unix 舊版唯讀群組／其他權限的子目錄可沿用於已驗證的私有 home。
  - [x] 驗收：本機完整套件分兩批驗證，249 項案例中 247 項通過、2 項 POSIX 案例跳過。

- [x] **第 6 輪・1｜M3／T11：checkpoint 中斷防護** · [d0d0a96](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/d0d0a96586a7a6d5582ef9a70ed8692152df22a7)
  - 私有 journal 準備完成後，先在該 checkout 的 Git 目錄公布待完成 snapshot ID，再更新記憶檔。recover／validate／migration 回報待完成交易，換用 Registry 也不能啟動另一筆 checkpoint 或 Fork。
  - repair 依原 journal 核對 after-image 及目標 hash。若只剩標記清理，原檔與已完成 journal 保留；既有 v2 journal 仍可修復。
  - [x] 驗收：245 項案例中 244 項通過（含更新診斷斷言後的針對性重驗），1 項 POSIX 案例跳過。

### 2026-11-07

- [x] **追加原生入口時保留原檔權限** · [ababbdb](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/ababbdba557060e409157bcf40fa97ac3989d4a7)
  - 既有原生指令檔改為核對 file identity／原文後只追加，保留原 ACL／mode，避免整檔替換繼承較寬的父目錄權限；新檔仍為 create-only 原子公布。
  - 原文先備份，短寫入明確失敗，保留原始前綴並拒絕半段標記的自動續做；文件明示追加不保證 crash-atomic。
  - 新增原生 Windows DACL／Unix mode／file identity 保留及部分追加故障注入案例，共 20 項原生入口測試。
  - [x] 驗收：權限保留修正另通過 40 項受影響測試；涵蓋檔案身份與部分追加失敗。

- [x] **第 5 輪・3｜M6：原生 Agent 入口引用** · [f4fc260](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/f4fc260be542b350893d8d6ab90b62eb8b43de54)
  - adapter --native：獨立唯讀預覽及明確 hash 套用原生 AGENTS.md／CLAUDE.md 條件式短引用；共享流程維持單一來源。
  - 新 CLAUDE.md 明示匯入共享 AGENTS.md，避免原生載入規則遮蔽原有規範；Codex root override 存在時拒絕自動追加。
  - 保留原始 bytes／BOM／換行，先保存受限私有原文備份，重新核對依賴／原檔／計畫後逐檔追加；相同引用冪等，中斷以新預覽續做。
  - 自訂／重複／不完整或 fenced 標記、未閉合 Markdown、連結、憑證、超限、變動及未確認備份權限均拒絕；18 個新案例，不自動修改真實專案規範或全域設定。
  - [x] 驗收：完整套件 237 項，Windows 跳過 1 項 POSIX 案例，其餘通過；涵蓋原文、備份、匯入及衝突。

- [x] **第 5 輪・2｜M3：新建私有資料目錄的權限保護** · [8ad47f5](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/8ad47f51ddd5a0cb953c13da3398ebdc310861ea)
  - registry init 明確建立全新的私有 Registry home；register 與離線 checkpoint 首次建立 home 時共用保護。
  - Windows 在 CreateDirectoryW 當下套用受保護、可繼承的使用者／SYSTEM／Administrators DACL，檢查 persistent ACL 支援並重新讀取驗證；Unix 使用 0700 並核對 owner／mode／extended ACL。
  - 既有目錄不改權限、不當成已強化；建立競態、未確認 ACL 或失敗均停止私人 payload 寫入，保留空目錄供檢查。
  - 新增 13 案例，含真實 Windows Everyone 父目錄授權與子檔繼承，以及無 Registry 的 checkpoint。
  - [x] 驗收：完整 218 項及最後 13 項受影響測試均完成；兩批在 Windows 各跳過 1 項 POSIX 案例。

- [x] **第 5 輪・1｜M4／T10：統一恢復的記憶提交辨識** · [2ff6be6](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/2ff6be68b4e160320fce8dc2c1a0d1692c19fa2d)
  - 一般 recover 與 compact／validate／migration 統一共用有界提交歷史證據，避免記憶提交的 self-reference HEAD 差異誤報過時。
  - head_evidence 保留保存／當前 HEAD、分類及提交數；同一恢復中共用來源證據，不重複查詢。
  - 逐筆歷史／merge parents 保留程式碼改動後還原的過時診斷；分岔、缺失、超限或未知 metadata 腳本不自動放行。
  - 8 個新案例，並更新原本僅 migration 能解釋的記憶提交案例；不降低 Git／checkpoint／branch／內容檢查。
  - [x] 驗收：完整 206 項測試通過，涵蓋純記憶提交、程式改動後還原、分岔及不完整歷史。

### 2026-10-29

- [x] **Windows 測試使用同一個暫存目錄實際路徑** · [80af82f](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/80af82faf9e1e610289285328a30987e8fa58120)
  - Windows runner 的 TEMP 可能是 8.3 短名稱；測試 Workspace 統一 canonical 根目錄，使 mock 與正式 Registry 的已解析路徑一致，保留私人 Vault 拒讀／不可讀副本斷言。
  - [x] 驗收：比對測試輔助程式與既有斷言，短名和長名指向同一根目錄；未授權 Vault 拒讀、不可讀副本的檢查均保留。

- [x] **Clone 後保留目的地換行設定** · [b4dc171](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/b4dc171e2198a5c03f97ebb179d1ea26a8ada27b)
  - CI 發現遷移 fixture 的一次性 -c core.autocrlf 設定沒有保留到目的地，Linux 隨後正確偵測到 dirty worktree。
  - 改用 clone --config 持久設定並驗證目的地值；新增目的地設定改變後仍須要求審查的回歸案例，保留原 byte／hash 驗收要求。
  - [x] 驗收：16 項 migration 測試通過，包含重新 Clone 及目的地設定漂移的診斷。

- [x] **第 4 輪・3｜M8：套件與 CI 安裝驗證** · [2407ce1](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/2407ce1e13476b81934261f8f291d36a03ad40ec)
  - 明確的 sdist 文件／測試／示範 manifest、SPDX MIT／license-files、project URLs 與可選 dev 建置依賴。
  - verify_distribution.py：artifact 路徑／inventory／metadata／license／entry point 檢查，在獨立 venv 離線安裝、驗證來源並執行示範及完整測試。
  - Windows／Ubuntu × Python 3.11／3.12 CI，官方 Actions 固定 SHA、唯讀內容權限，不持久保存 checkout 憑證。
  - 5 個 artifact 防護／依賴比較案例及發布前檢查表；未建立 release、tag 或 PyPI 上傳。
  - [x] 驗收：本機由 sdist 建立 wheel，獨立環境離線安裝後 pip check、示範及完整 197 項測試通過。CI 矩陣已建立。

- [x] **第 4 輪・2｜M7：移機前可攜性預檢** · [29ebc43](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/29ebc4326b90e4e600c50fc261b37d4ab365c18e)
  - migration check --mode github/local：唯讀檢查來源身份、checkpoint／章節、Git 保存差異、byte-exact HEAD、local tracking evidence、待完成 journal 及疑似已追蹤的私有 artifacts。
  - --knowledge 只使用明確既有 grant；缺失／未完成／損壞／超限明示，不自動授權或建立替代 Vault。
  - migration rules 預覽／hash 確認套用四檔的 -text 規則，保留既有 .gitattributes、index、全域設定；檢查 filter／encoding override。
  - 新機定位與遷移指南；本地 bare remote 的 CRLF Clone／新 Registry／不同 Vault 路徑及 staged／unstaged／untracked 複製驗證。
  - [x] 驗收：完整 192 項測試通過，含單機 bare remote Clone、新 Registry 與本地複製後保留 staged／unstaged／untracked。

- [x] **第 4 輪・1｜M3／M7：本機私有資料權限稽核** · [b2f1764](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/b2f17646da474e6e770c6d90b29d0df0746bc167)
  - registry audit：不依賴 Git 的本機 Registry／已知私有 artifacts 權限稽核，最多 1024 項。
  - Windows 原生 owner／DACL／ACE 讀取與保守授權分類；Unix owner／mode／extended ACL 未確認診斷。
  - 權限不足、未知 ACE、null／empty DACL、連結、多 hard links、巢狀或超限不誤報安全。
  - 不讀正文、不改 ACL／設定、不建立 Registry；新增 10 案例，含真實 Windows Everyone grant fixture。
  - [x] 驗收：完整 177 項測試通過，無跳過；涵蓋不讀正文的權限稽核及真實 Windows 臨時 Everyone grant。

### 2026-10-22

- [x] **第 3 輪・3｜M5：跨筆記知識替代交易** · [4bce136](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/4bce1367ce2bb43073eb0ef38cd074d5d2fe91a2)
  - knowledge supersede 預覽、私有 before/after 計畫、完整 payload 路徑與明確 hash 套用。
  - 雙向 supersedes／superseded_by、supersession_reason、revision／來源追蹤；保留正文、環境、證據與歷史鏈，不自動合併。
  - Repo／Vault 鎖、完整目錄與 payload 檢查、備份、pending 標記、中斷續做及完成後冪等；人工修改拒絕覆蓋。
  - get/search/validate --knowledge 拒絕未完成狀態，讀取前後收據檢查防止交易完成期間的混合結果。
  - 單篇提案不可修改替代原因／關聯或復活 superseded 筆記。
  - [x] 驗收：完整 167 項測試通過，無跳過；雙向替代關係、交易中斷、續做與人工修改保護均有案例。

- [x] **第 3 輪・2｜M6：Codex／Claude 最小適配入口** · [73fb3d5](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/73fb3d5582ad6cb37007c0cd0963c51a146d0934)
  - adapter --agent codex/claude-code/all 預覽完整檔案；--apply --expect-plan 才建立獨立 Markdown 手動入口。
  - 一份 WORKFLOW 共用恢復、核對、降級及事件驅動保存流程，Agent 入口只指定名稱與觸發條件。
  - 目標／身份／模板 hash 與合作鎖防護，不同內容整批拒絕、相同檔保留；不修改既有規範、全域設定或權限。
  - Codex／Claude 新對話指南、人工選配引用與實機驗收邊界。
  - [x] 驗收：完整 147 項測試通過，含唯讀預覽、相同內容冪等及中斷後重新預覽。

- [x] **第 3 輪・1｜M4／T15：有界恢復摘要** · [1bc0914](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/1bc091419da1a5b94ffa0627bf0dc6843ea40176)
  - recover --compact：預設 32 KiB、可調 8–64 KiB 的 UTF-8 JSON 輸出上限，包含排版與換行。
  - 以來源 hash／完整性／Git 差異為基礎，優先保留任務、Blockers、下一步及風險，讀到長筆記末尾章節。
  - 省略數量與章節截斷明示；不推論事實、不讀知識、不修改資料，保留既有完整 recover 介面。
  - 10 個新增案例覆蓋實際 CLI bytes、Unicode／跳脫、缺失／過時、唯讀與完整介面相容性。
  - [x] 驗收：完整 137 項測試通過，含 8／32 KiB 實際 CLI 輸出、截斷數與長篇末尾的 Blockers。

- [x] **第 2 輪・3｜M2：Vault 副本內容衝突** · [1687808](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/1687808b911795c568ddc830df1af4a4763bbd5b)
  - vault compare/select：已註冊副本的有界唯讀比較、機器可讀 hash、衝突及明確權威選擇。
  - Resolver 比對已授權身份及本專案索引；知識操作額外比對授權 Knowledge，不在普通恢復時掃描知識。
  - 本機 replica_resolutions 綁定專案、候選及比較 hash；內容改變使舊確認失效，register --select 不能略過分歧。
  - 缺失舊路徑明示，不可讀／錯身份／損壞候選拒絕確認；不自動合併、同步、刪除或建立替代 Vault。
  - 14 個新案例覆蓋比較、CLI、授權、過期確認、知識分歧及不變更原資料。
  - [x] 驗收：完整 127 項測試通過，無跳過；涵蓋索引分歧、過期比較 hash、選定前後 Vault bytes 不變。

- [x] **第 2 輪・2｜M2：獨立 Fork 身份** · [ee0d3b1](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/ee0d3b16df25b0d4973e3811a7718bae67ed8617)
  - project fork 明確目標 Vault、私有計畫／原檔封存、hash 綁定預覽與套用。
  - 新 Project／Memory ID、空白交接與反向索引，不讀取來源 Vault 或繼承私人知識／grant。
  - 僅替換四個 UAML 管理檔；原程式碼與 Git index 保留；人工變更／Remote 變更／payload 竄改拒絕。
  - Manifest 最後切換、中斷續做及完成後冪等；trust 與身份變更使用同一 Repo 合作鎖。
  - [x] 驗收：完整 113 項測試通過，含新 ID、來源 Vault 零讀取、既有工作樹保留及中斷續做。

- [x] **第 2 輪・1｜M1／M4：唯讀 validate** · [e1e4c5f](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/e1e4c5f8b1ee1fc0dcea8ee923418d8550d9108c)
  - 唯讀 validate 與可選 --knowledge，集中回報綁定、記憶、checkpoint 與 Git 差異。
  - 必填章節的非空／唯一檢查，排除程式碼區塊的假標題。
  - 已授權的知識缺失引用、supersession 正反關係與循環檢查。
  - 11 個驗證案例，保留部分可讀資料、不執行筆記、不修改或修復內容。
  - [x] 驗收：完整 101 項測試通過，含缺失／重複章節、fenced 假標題、知識引用與 CLI 退出碼。

- [x] **第 1 輪・3｜M5：知識去重與安全修訂** · [e6872ef](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/e6872ef5d41c3320e1a1e42e1224d24acc68772d)
  - 新增時精確去重；相同環境的 Unicode/CJK 近似候選僅提議，需 review_hash 與明確保留旗標。
  - 版本、OS、架構、前置條件先分組，保留否定詞，不自動合併不同條件記錄。
  - knowledge propose/apply：本機提案、差異、payload hash、原檔 hash、整份目錄 hash、checkout／Vault 核對與原內容備份。
  - 修訂必須保留來源／建立時間並遞增 revision；步驟或環境變更不能沿用 verified 舊驗證時間。
  - 中文／否定／版本、雙程序重複新增、提案過時／竄改、手動修改與 CLI 測試。
  - [x] 驗收：完整 90 項測試通過，含中英文去重、並行新增、過期提案與人工修改保護。

- [x] **第 1 輪・2｜M5：共用知識儲存與搜尋** · [d9e4184](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/d9e4184eabd8e941cb310be03b2a292c01fd836d)
  - knowledge add/get/search、單層有界 Unicode 檢索、環境與精確版本篩選。
  - project trust --knowledge none/read/write，舊 grant 預設沒有知識權限。
  - Knowledge Schema、verified 證據要求、來源／適用條件／hash 輸出與合成範本。
  - 跨專案授權、唯讀搜尋、損壞與超限降級、秘密拒絕及 CLI 案例測試。
  - [x] 驗收：完整 69 項測試通過，含跨專案授權、唯讀 Unicode 搜尋與超限降級。

- [x] **第 1 輪・1｜M3：中斷 checkpoint 安全復原** · [20df720](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/20df72010d4744cb0f964fb161143e3c017fa27a)
  - checkpoint journal v2 在寫入前保存可驗證 before/after payload。
  - repair 唯讀預覽與明確套用；綁定 plan_hash、Project／checkout 身份與每個目標 hash，checkpoint 最後公布。
  - 人工編輯、損壞 payload、遺留鎖與舊 journal 安全拒絕；已完成交易不得覆蓋後續內容。
  - 復原、CLI 與拒絕案例測試；此項獨立 Commit／Push 後才開始下一項。
  - [x] 驗收：完整 57 項測試通過，含 11 個 repair 案例，涵蓋兩個中斷點、過時 plan hash 與人工編輯保護。

- [x] **M1–M4 首批 CLI 雛形與安裝示範** · [2101012](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/2101012113c875e16be199b41940826bceee2d79)
  - Python CLI 雛形 `0.1.0.dev0`、本地隔離安裝方式與一次性示範。
  - 嚴格 YAML／JSON 解析、UUID 與標準記憶路徑驗證、連結越界防護。
  - Vault／Project 初始化、Registry 註冊與重新定位、候選選擇及 checkout 授權。
  - 唯讀 Binding Resolver、Git 觀察與 State／Handoff 恢復，支援 JSON 與錯誤碼。
  - 手動編輯 Markdown 後 checkpoint：更新快照、hash、備份、交易紀錄與中斷偵測。
  - 隔離自動測試，涵蓋未授權 Fork、搬遷、未提交變更、過時內容、Windows junction、鎖與中斷。
  - `roadmap.md` 改名為 `ROADMAP.MD`，同步更新文件引用。
  - 記錄使用者對部分 Phase 5 雛形的授權與實際範圍。
  - [x] 驗收：Windows 10 build 19045 的 46 項自動測試全數通過；本機 editable 安裝、pip check、一次性示範與文件連結檢查通過。

### 2026-10-18

- [x] **Phase 1–4 研究、規格、架構與實作計畫草案** · [b65f8fc](https://github.com/Zimkjdv/universal-agent-memory-lite/commit/b65f8fc8e30e6e1e29bd8e055bfda46b0b3c1588)
  - 建立 UAML 專案介紹及文件導覽。
  - 保存 Phase 1–4 的研究、產品需求、架構與資料格式草案。
  - 記錄 Repository–Vault Binding、Registry、checkout 授權與 Resolver 設計。
  - 記錄安全更新、去重、過時記憶與異常中斷處理方案。
  - 建立分階段實作計畫、16 項驗收規格及待批准決策清單。
  - 研究引用固定 Obsidian Mind Commit，區分靜態分析、上游 CI 與未執行的實機驗證。
  - [x] 驗收：文件可逐項對照三層權威來源、M0–M8 出口、T01–T16 驗收條件及待決策事項。此筆驗收限於文件交付。
