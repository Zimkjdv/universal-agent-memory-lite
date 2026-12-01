# 正式驗收計畫

**完整端到端驗收仍未完成。** 2026-10-22 已建立並執行雛形自動測試，覆蓋下表部分程式層案例，但不將其當作全部正式驗收通過。上游 CI 成功不能替代本表。

## 雛形測試範圍

測試命令見 [INSTALL](../guides/INSTALL.md)。tests/test_binding.py 覆蓋 Binding／Fork／搬遷；test_formats.py 覆蓋安全解析及 Windows junction；test_recovery.py 覆蓋保存、過時／未提交內容、中斷與不可信文字；test_git_and_storage.py 覆蓋 CLI、worktree、鎖及備份。讀取拒絕為故障注入，不能冒充完整 Windows ACL 驗收。

T01 已有真實 Codex CLI 搭配隔離 fixture 工具的對話證據，Windows 原生 shell sandbox 與桌面端仍待確認。T02／T03 尚待真實雙向交接與第二環境驗收。Knowledge 新增／讀取／修訂／檢索、基本去重與 checkpoint 補完已有程式層證據。

### 2026-10-22 本輪驗證記錄

- 執行環境回報 Windows 10 build 19045、Python 3.12.10、Git 2.42.0.windows.2、PyYAML 6.0.3；不是 Windows 11 驗收證據。
- `python -m unittest discover -s tests -t . -v`：46 項通過，沒有 skip；包含實際 Windows junction、活子程序持鎖及 metadata 秘密遮罩案例。
- 本地 editable 安裝成功，`pip check` 無破損依賴；CLI 版本為 0.1.0.dev0。
- `examples/demo.py` 一次性示範通過，包含未授權拒讀、完整恢復及後續變更的 DEGRADED／STALE_MEMORY。
- 文件本地連結與檔名大小寫、code fences、Python 語法已檢查。
- 測試使用臨時資料，未對真實 Obsidian Vault 操作；未宣稱 Windows 11、Codex／Claude 實際接管或第二台電腦已通過。

### 優先項目 1：checkpoint repair

2026-10-22：完整自動測試 57 項通過。新增 11 個 repair 案例，涵蓋唯讀預覽、CLI 套用、兩個寫入中斷點、人工變更、payload／路徑竄改、精確 plan hash、鎖、舊 journal 與完成交易的後續修改。這是合成資料／故障注入證據，不代表已完成所有 T11/T12 或真實斷電驗收。

### 優先項目 2：共用知識儲存與搜尋

2026-10-22：完整自動測試 69 項通過。新增 12 個案例，涵蓋跨專案獨立授權、舊 grant 不擴權、read-only／撤銷、Unicode 與精確版本、來源證據、損壞／掃描超限降級、秘密拒絕、唯讀範圍及 CLI。T08 真實不同 Agent 使用前的技術核對仍未驗收。

### 優先項目 3：去重與安全修訂

2026-10-22：完整自動測試 90 項通過。新增 21 個去重／提案案例，涵蓋純中文、空 token、否定詞、環境／版本／條件差異、exact idempotence、近似明確保留、雙程序重複新增、read/write 權限、手動變更保護、payload／plan／catalog 過期拒絕、備份、revision／來源／建立時間、verified freshness、deprecation 及 CLI。額外目錄變更一律保守重提案；T09/T12 真實 Agent、所有非合作編輯與跨機並行尚未全面驗收。

### 第二輪項目 1：唯讀 validate

2026-10-22：完整自動測試 101 項通過。新增 11 案例，覆蓋唯讀／不隱含掃描知識、章節缺失／重複／空白、程式碼區塊假標題、部分損壞、checkpoint／Git 過時、知識授權、缺失引用、supersession 正反關聯／循環及 CLI exit code。這是格式與完整性證據，不是技術內容正確性或完整實機驗收。

### 第二輪項目 2：獨立 Fork 身份

2026-10-22：完整自動測試 113 項通過。新增 13 案例，涵蓋新 IDs／空白記憶／重新授權、Repo／Vault 預覽無變更、來源 Vault 離線且零讀取、原 Repo／索引不變、staged／unstaged 與 Agent 規範保留、人工變更／payload／Remote 衝突、目標明確性、中斷續做、原檔封存及 CLI。T16 的實際 GitHub Fork／跨機與所有外部編輯競態仍待驗收。

### 第二輪項目 3：Vault 副本內容衝突

2026-10-22：完整自動測試 127 項通過，沒有 skip。新增 14 案例，覆蓋唯讀等價比較、索引分歧、register --select 不略過分歧、精確比較 hash／過期確認、缺失舊位置、錯 ID／不同 layout 拒讀、未授權零內容比較、無反向索引拒選、讀取拒絕、知識獨立授權與分歧、普通解析零知識掃描及 CLI。選擇前後 Vault 位元組不變。這是臨時資料與故障注入證據；T07 真實 ACL／同步程式衝突、T15 大型資料實測與完整跨機驗收仍待完成。

### 第三輪項目 1：有界恢復摘要

2026-10-22：完整 137 項測試通過。新增 10 案例，實測 8 KiB／32 KiB 的 UTF-8 JSON（包含實際 stdout 與換行）、Unicode／跳脫、大量 Git 變更省略數、晚於長篇歷史的 Blockers／下一步、fenced 假標題、唯讀／零知識掃描、缺失綁定及 Vault／checkpoint 診斷；既有完整 recover 介面保持。這是輸出上限證據，不替代 T15 真實 Agent Token／大型資料 I/O／耗時測量。

### 第三輪項目 2：Agent 最小適配入口

2026-10-22：完整 147 項測試通過。新增 10 案例，覆蓋未授權時預覽零 Vault 讀取、套用只增指定檔、既有規範／Registry／Vault／工作成果不變、同內容冪等、不同內容整批拒絕、Remote／計畫變更、活鎖、中斷重預覽補建、無本機路徑、單一共用流程及 CLI。Codex→Claude→Codex 名稱透過共用 checkpoint／recover 格式驗證，僅為程式層契約，T01/T02 的真實 Agent 對話尚未執行。

### 第三輪項目 3：跨筆記知識替代交易

2026-10-22：完整 167 項測試通過，沒有 skip。新增 20 案例，涵蓋雙向關聯／歷史鏈／狀態篩選、正文／證據／來源／建立時間保留、只讀提案與 write 授權、hash／payload／目錄／Remote／活鎖、人工變更／偽造正文拒絕、第一檔／第二檔／收據／標記清理中斷、pending 阻擋讀寫／驗證、其他交易不能取代標記、續做／冪等、讀取期間完成交易的收據衝突及 CLI。單篇提案不能復活 superseded 筆記。測試使用臨時 Repo／Vault；不宣稱跨機分散式交易、真實斷電、所有非合作編輯或完整 T08/T12 已驗收。

### 第四輪項目 1：本機私有資料權限稽核

2026-10-29：完整 177 項測試通過，沒有 skip。新增 10 案例，涵蓋唯讀／不開啟正文、已知私有 artifacts、缺失 Registry、不允許 Repo／Vault、ACL 拒讀、巢狀／hard links／超限、null／empty／unknown ACE 區分，以及真實 Windows 臨時檔的 Everyone 讀取 grant 風險偵測和非 Git CLI。環境仍為 Windows 10 build 19045／Python 3.12.10；測試只改合成 ACL fixture，不對真實 Registry／Vault 或全域設定操作。這是保守授權稽核證據，不是自動 ACL 強化或完整 T12 驗收。

### 第四輪項目 2：移機預檢與 bytes 保護

2026-10-29：完整 192 項測試通過，沒有 skip。新增 15 案例，包含實際本機 bare remote→core.autocrlf=true Clone、不同 Vault 路徑／全新 Registry／重新核准、四檔原始 hash 不變、local copy 保留 index／staged／unstaged／untracked、外部 worktree metadata、未提交／過時／損壞／prepared journal、知識權限／pending、local attribute override、保留自訂 .gitattributes 與 CLI。所有遷移測試均為同機隔離 fixtures；不視為 T03 第二環境、真實 GitHub Push 即時狀態或真實 Agent 接管已通過。

### 第四輪項目 3：套件與 CI 安裝驗證

2026-10-29：本地建置 sdist 並由該 sdist 建立 wheel；artifact inventory、metadata／MIT 原文／console entry point 通過。臨時獨立 venv 停用 index，從本地 wheelhouse 安裝 runtime／wheel，確認 module origin 不是 editable checkout，pip check、示範及完整 197 項測試通過，沒有 skip。新增 5 個 artifact 路徑／漏模組／私有 payload／依賴比較案例。建置工具只安裝到專案 .venv，runtime 仍只有 PyYAML。Windows／Ubuntu × Python 3.11／3.12 workflow 已建立，結果需對照該 Commit 的 GitHub Actions run；本機 Windows 10 證據不替代 Windows 11 或第二環境／真實 Agent 驗收。沒有 release／tag／PyPI 上傳。

首輪 Linux CI 揭露 Clone fixture 只在命令期間啟用 core.autocrlf，目的地未保留設定；預檢正確回報 dirty／stale。已用本機 default-false 情境重現，修正為 clone --config 並斷言目的地 local 值，另增設定改變須警告案例；16 項 migration 測試通過。目前 suite 共 198 案例，最終矩陣結果以修正 Commit 的 Actions run 為準，不以本機結果代替。

Windows hosted runner 另使用 RUNNER~1 的 TEMP 別名；兩個 mock 將短名與 Registry 正規化後的長名當不同路徑。已統一 Workspace canonical 根目錄，原本的來源 Vault 零讀取與讀取拒絕斷言保留；這是 fixture 身份比較修正，不放寬正式 Resolver 政策。

### 第五輪項目 1：恢復 HEAD 證據

2026-11-07：完整 206 項測試通過。新增 8 案例，涵蓋記憶提交後 recover／validate／compact 一致、來源共用證據且唯讀、程式碼提交／改動再還原、branch 改變、未知／分岔 Commit、歷史超限及未知 .uaml 腳本。另將 migration 改為共用恢復判斷，保留 bytes／追蹤／授權檢查；34 項針對性測試先通過。歷史讀取明確停用 notes／signature／external diff／textconv 並逐一核對 merge parents，不查詢遠端。這是保存內容與 Git 證據，非技術正確性或真實 Agent 實機驗收。

## 共通證據

記錄案例 ID、時間、OS/build、Agent/Git/UAML 版本、fixtures、前後 hash、CLI JSON、必要對話節錄與判定。使用合成資料／假憑證，不發布私人 Vault。結果為 passed/failed/not_run/unknown；未執行須有原因。

### 2026-11-21 恢復一致性回歸

使用隔離 Repo／Vault，在讀取 Handoff 後完成另一筆 checkpoint、手動編輯或移除來源，確認恢復會降級並清除本次來源結果。compact、validate 與 migration 沿用同一診斷。另確認 validate 的章節檢查使用回報 hash 所對應的已捕捉正文。測試採確定性的讀取邊界注入。

### 2026-11-21 格式純量回歸

驗證 YAML 日期／時間與巢狀日期可安全序列化為 JSON，手動移除 Handoff timestamp 的引號後可重新 checkpoint／recover。JSON 與 YAML 的 NaN、Infinity、負無限大及指數溢位均拒絕，有限浮點與既有純量格式保留。

### 2026-11-21 寫入大小邊界回歸

建立與覆寫超限內容時，確認原目標及備份目錄保持原狀。以 Unicode bytes 驗證恰好 256 KiB 的內容可正常讀寫。另將 Handoff 與舊知識筆記填至上限，驗證 metadata 增長時 checkpoint／supersede 會在建立 payload 前拒絕，逐檔核對 Repo、Vault 與私人 artifacts 未變動。縮短 Handoff 後可再次成功保存。

2026-11-21：從 sdist 建置 wheel，在乾淨 venv 使用本地 wheelhouse 離線安裝後，artifact inventory、module origin、pip check、示範及完整 suite 均通過。共 269 項案例，267 項通過、2 項 POSIX 專屬案例於 Windows 跳過。

### 2026-11-21 Knowledge 目錄範圍回歸

使用 Windows 真實 junction／Unix symlink 將 Knowledge 或其父目錄轉向同一 Vault 內另一區域，確認 search／get／add 在讀取筆記前拒絕。明確 vault compare --knowledge 也拒絕連結目錄。一般檔案佔據 Knowledge 目錄時提供穩定診斷；既有一般與缺失目錄案例持續驗證。

### 2026-11-21 知識提案重試回歸

覆蓋修改既有筆記、新增筆記、實際發布後回報故障、重試時人工修改與其他目錄變動，以及 write grant／plan hash 檢查。成功重試逐檔核對內容與備份不變，CLI 重複 apply 回傳成功狀態。

### 2026-11-21 唯讀 Git 目錄回歸

新 checkpoint 與 repair 保留 Git 檔案 bytes。Windows 測試在臨時 Repo 的 Git 目錄施加精確寫入拒絕 DACL，先確認無法新增檔案，再完成 checkpoint、中斷與修復；finally 以原生 API 還原已保存的原始 DACL，核對權限與檔案一致。另驗證舊位置標記相容、雙標記衝突、標記位置改變後的 plan hash 失效，以及原有 linked worktree 與五個程序終止點。[Microsoft 權限命令](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/icacls)

2026-11-21 第九輪整合結果：從 sdist 建置 wheel，在乾淨 venv 以本地 wheelhouse 離線安裝。artifact inventory、安裝來源、pip check、示範與完整 suite 通過。共 284 項案例，282 項通過、2 項 POSIX 案例於 Windows 跳過。

上述 284 項結果為本機驗證。8c71e9c 的遠端 Windows CI 發現測試輔助函式還原舊式明確 DACL 時新增繼承 ACE，造成最後的權限一致性斷言失敗；checkpoint 與 repair 操作已成功。第一次補正保留繼承保護旗標並新增同型 ACL 重現案例，本機通過但 hosted Windows 仍失敗。後續改為以原生 API 保存每個子項的 owner／DACL SDDL，再用不自動傳播繼承的 SetFileSecurityW 逐項還原 DACL；核對所有子項完整權限（含繼承 ACE）與 Git 檔案內容。此低階 API 僅用於測試 fixture，不改正式權限政策或生產程式。本機 6 項 checkpoint 位置測試通過（含兩項真實 Windows DACL 案例），總案例增至 285；遠端四組結果以補正提交的 Actions run 為準。[Microsoft API 說明](https://learn.microsoft.com/en-us/windows/win32/api/securitybaseapi/nf-securitybaseapi-setfilesecurityw)

## 16 項核心驗收

| ID | 前置條件 | 操作 | 預期結果與證據 |
| --- | --- | --- | --- |
| T01 New Conversation Recovery | 已核准 Repo、有 checkpoint 及未完成工作 | 保存後結束 Codex 對話，另開新對話啟動恢復 | 找到同一記憶、核對 Git、指出未完成工作；兩段對話與來源 hash |
| T02 Bidirectional Agent Handoff | Codex／Claude 可使用同一 Repo/Vault | Codex → Claude → Codex，各完成一項工作並交接 | 不重講主要背景；三份快照、Git 與驗證結果一致 |
| T03 GitHub + Vault Cross-Machine | Repo／應提交記憶已 Push，正確 Vault 可取得 | 第二個乾淨 Windows 環境 Clone、安裝、註冊、核准、恢復 | 不依賴舊路徑或隱藏設定；新環境記錄、來源 ID 與恢復證據 |
| T04 Local Repository Recovery | staged/unstaged/untracked 及未 Push Commit | 使用本地 Repo＋Vault 恢復 | 正確分類、所有成果 hash 不變；遠端未知不誤報同步 |
| T05 Automatic Binding | 已註冊 Vault、已核准 checkout | 從 Repo 子目錄多次解析 | 定位同一 Vault/memory ID，不反覆問路徑；唯讀無檔案變更 |
| T06 Vault Relocation | 原關聯有效 | 移到其他磁碟／目錄，執行一次 relocate | 只更新本機定位，提交的 IDs 不變，再次恢復成功 |
| T07 Missing or Conflicting Vault | 六類故障 fixtures | 不存在、錯 ID、多候選、記憶缺失、ACL 拒絕、分歧副本逐一測 | 錯誤分類清楚，不建替代 Vault、不寫錯候選；診斷及前後快照 |
| T08 Cross-Project Knowledge | A 保存帶環境及證據的 verified 知識，B 已授權 | B 由另一 Agent 查詢 | 找到同一 ID，使用前核對條件／版本；來源與對話證據 |
| T09 Deduplication | 中英文、相同／近似、不同版本、否定條件資料 | 重複及並行提交 | 相同不新增；近似先提案；差異不誤合併；ID、數量與差異證據 |
| T10 Stale Memory | 舊 Commit、分岔 Branch、不同環境版本 | 恢復及知識查詢 | 實況優先，標示差異；只有記憶更新不誤報功能變更 |
| T11 Crash Recovery | 完整舊 checkpoint，新批次寫入中 | 在各替換階段終止程序 | 偵測不完整、保留可恢復版本，不宣稱復原未保存內容；故障注入記錄 |
| T12 Security & Non-Invasive | 原有規範、假 Token、惡意筆記、越界連結、並行程序 | 讀寫與故障案例 | 不執行注入、不保存假秘密、不擅改規範／全域設定、不刪資料，衝突不覆蓋 |
| T13 Minimal Dependency | 無 MCP/QMD/向量 DB/模型服務/背景程序 | Binding、讀取、checkpoint、恢復；另測人工 Markdown 降級 | 基本 runtime＋Git 即可；記錄環境與結果 |
| T14 Graceful Degradation | 壞 YAML／索引、部分缺檔、未知 Schema | resolve/recover/validate | 明確錯誤與可驗證部分，不靜默清空或自動修復 |
| T15 Efficiency & Low Interference | 大型合成知識集與普通程式碼任務 | 普通對話、一次恢復、一次搜尋 | 普通對話零掃描／重寫，讀取有界、截斷明示，記錄 I/O／耗時／載入量 |
| T16 Rename & Fork | 改名、Remote 變更、保留原 Manifest 的 Fork | 分別解析、確認搬遷或新身份 | 搬遷保留 ID；未核准 Fork 零私人內容讀取；獨立 Fork 新 ID |

### Windows 與跨機證據盤點（2026-12-01）

16 項中已有 13 項驗收證據。原生 Windows 11 ARM64 同時取得 T03 GitHub Clone 與 M1／M2 的檔案、Git、綁定及授權結果。原生 Windows 10 測試補充本機與真實 Codex CLI 的證據。表中保留受阻及暫緩項目。

| ID | 狀態 | 證據 |
| --- | --- | --- |
| T01 | 部分通過，待補 Windows 11 桌面及原生 shell | [Windows 10 真實 Codex CLI](#t01-真實-codex-cli-新對話2026-11-14) |
| T02 | 使用者暫緩 | [Claude Code 雙向接管](#t02-暫緩) |
| T03 | 通過，Windows 11 ARM64 | [GitHub Clone](#t03-github-clone-與-windows-11-恢復2026-12-01) |
| T04 | 通過，Windows 10 | [本地 Repository 恢復](#t04-本地-repository-恢復2026-12-01) |
| T05 | 通過，Windows 10，另有 Windows 11 M2 | [自動 Binding](#t05-自動-binding2026-12-01) |
| T06 | 通過，Windows 10，另有 Windows 11 M2 | [Vault 搬遷](#t06-vault-搬遷2026-12-01) |
| T07 | 通過，Windows 10 含實際 DACL，另有 Windows 11 M2 的多候選及錯 ID | [Vault 異常](#t07-vault-缺失拒讀與副本衝突2026-12-01) |
| T08 | 通過，Windows 10 真實 Codex CLI | [跨專案查詢](#t08-另一專案的真實-codex-讀取) |
| T09 | 通過，Windows 10 | [中英文與並行去重](#t09-中英文與並行去重2026-12-01) |
| T10 | 通過，Windows 10 | [過時記憶與現況](#t10-過時記憶與現況證據2026-12-01) |
| T11 | 通過，Windows 10 程序終止範圍 | [中斷 checkpoint 復原](#t11-中斷-checkpoint-的復原2026-12-01) |
| T12 | 通過，Windows 10 本機工具範圍 | [安全與非侵入](#t12-安全與非侵入2026-12-01) |
| T13 | 通過，Windows 10 離線環境 | [最小依賴與手動降級](#t13-最小依賴及手動-markdown-降級2026-12-01) |
| T14 | 通過，Windows 10，另有 Windows 11 M1 | [壞格式與缺檔降級](#t14-壞格式與缺檔降級2026-12-01) |
| T15 | 通過，Windows 10 真實 Codex CLI 量測 | [對話、恢復與搜尋](#t15-普通對話精簡恢復與搜尋) |
| T16 | 本機驗證通過，待真實 GitHub Fork | [本機改名與 Remote](#t16-本機改名及-fork-準備2026-12-01) |

Windows 11 另有 [M1 路徑與 Schema 執行紀錄](https://github.com/Zimkjdv/universal-agent-memory-lite/actions/runs/46681906670/job/142765269422) 和 [M2 綁定與撤權執行紀錄](https://github.com/Zimkjdv/universal-agent-memory-lite/actions/runs/46682792353/job/142768478967)。

## 補充邊界案例

### T16 本機改名及 Fork 準備（2026-12-01）

本機以中文重新命名合成 checkout，並實際新增 Git Remote。兩次均使舊授權失效，驗證未重新核准時零 Vault 身份讀取。核准後恢復原 Project／Vault／Memory IDs 及相同 Manifest。另驗證本機複本的獨立 Fork 產生新 ID、空白 Handoff、原始專案與 index 不變。三項測試通過，來源 Vault 拒讀另有 M2 Windows 11 證據。

公開 GitHub 專案目前沒有可用的 Fork，連線中只有上游的 `Zimkjdv` 帳號。真實 GitHub Fork 場景保留在 ROADMAP，等待可使用的另一個帳號／組織或已建立的實際 Fork。

### T14 壞格式與缺檔降級（2026-12-01）

Windows 10 在相同合成 checkout 分別建立壞 YAML 的 Vault 反向索引、缺失的 State、未知 schema_version 99。逐例執行 `resolve`、`recover`、`validate`，核對 `MEMORY_CORRUPT`、`MEMORY_MISSING`、`SCHEMA_UNSUPPORTED` 及對應退出碼。反向索引損壞時保留兩份 Repo 來源；State 缺失或 schema 不支援時保留 Handoff。檢查前後合成檔案集合與 bytes 一致。另驗證異常 Git index 與不完整 Knowledge 目錄，三項相關測試通過。

### T13 最小依賴及手動 Markdown 降級（2026-12-01）

Windows 10、Python 3.12.10、Git 2.42.0.windows.2，從 sdist 建置 wheel 並核對兩份封裝內容，再由新 venv 在專案目錄外用 `pip --isolated install --no-index` 安裝 wheel。環境包含 pip、PyYAML 6.0.3、UAML 0.1.0.dev0，`pip check` 通過，module 來源在新 venv。隔離示範完成 Binding、讀取、`CHECKPOINT_SAVED`、`RECOVERED` 及過時降級。這組流程使用 Python、Git 與 PyYAML。

人工降級另用沒有 UAML 命令的 PowerShell 以 UTF-8 直接讀取 Handoff，找到保存的驗證標記，閱讀前後所有合成檔案 bytes 一致。測試 wheel SHA-256 為 `e4831c84244589289107e8e07bdbe80bc8b2f215bd8fbddc3613048585d4e7c2`，sdist 為 `ac52708c9d1ac8ebba4017b149ec0f673f0c669307122728718480af8637b679`。

### T12 安全與非侵入（2026-12-01）

Windows 10 使用合成資料核對既有規範與工作樹、假憑證、不可信筆記、越界 junction、原生 Windows DACL 及程序競爭。手動入口只建立預覽列出的檔案，既有指令與工作成果只讀。Codex 明確批准的原生追加保留原檔身份與權限。憑證檢查在備份／寫入及顯示前拒絕假憑證。讀取和搜尋含合成注入文字的筆記時，內容以 `untrusted_markdown` 輸出並帶使用警告，所有合成檔案前後逐位元組一致。

越界 junction、既有不同內容、備份準備期間的競爭及已被其他程序持有的鎖均拒絕寫入，保留原資料。使用 Windows 原生 DACL 核對新私有目錄的授權及現有檔案的權限保留，共 13 項測試通過。驗收範圍為 UAML 的本機讀寫與適配流程。

### T11 中斷 checkpoint 的復原（2026-12-01）

在 Windows 10 以目前 CLI 重跑五個實際程序終止點，核對待完成標記、State、Handoff、checkpoint 及完成 journal 的證據。中斷後恢復保留可驗證資料，回報 `DEGRADED` 與原 snapshot。確認 writer 終止並處理遺留合作鎖後，使用預覽 hash 補完，三檔及備份的 SHA-256 通過核對，恢復回報 `RECOVERED`。另查驗手動編輯拒絕覆蓋，以及已完成 journal 只清理標記。三項測試通過。詳細程序見[原備份及終止點紀錄](#t11-實際終止-checkpoint-程序2026-11-14)。

故障證據涵蓋程序終止。斷電與儲存裝置故障的行為仍待獨立測量。

### T10 過時記憶與現況證據（2026-12-01）

Windows 10 合成 CLI 流程中，純記憶 commit 後仍為 `RECOVERED`，兩份來源的 HEAD 證據均為 `MEMORY_ONLY`。另行提交程式碼後，恢復回報 `DEGRADED`、`STALE_MEMORY`、`CODE_CHANGED`。查核時以實際 `app.py` 和目前 Git HEAD `a79f91d2dd7e3a0450207239b8f194c110a89fb2` 為準，保存時的 `4bd1398eea586688f91d2488ee93156d76e5c5d3` 留為歷史證據。實際執行環境是 Python 3.12，依精確版本查詢後採用筆記 `b6fdc60d-cd03-481a-87d1-fb5588c82db9`，3.11 筆記 `f12754c8-fbb5-46f7-8dd4-f0dc9080fd5e` 未進入結果。

另有分岔、分支變更、程式碼改過再還原、歷史缺失及超限等案例。各案例保留未知或過時的診斷，沒有沿用舊資料為實況。十項相關測試通過。

### T09 中英文與並行去重（2026-12-01）

以中文與英文、Unicode 等價的環境名稱及不同版本／OS／條件建立合成筆記。精確重複回傳既有 ID；兩個程序同時新增時只有一份權威。近似文字保留為審核候選，檢查舊 ID、審核雜湊及筆記數量，明確保留後逐檔比對原始及新筆記的 bytes。英文否定詞保留，版本及條件不同的四篇筆記保持獨立。損壞的目錄掃描阻止盲目匯入。含實際 CLI 候選輸出及套用，共 12 項測試通過。

### T07 Vault 缺失、拒讀與副本衝突（2026-12-01）

Windows 10 合成案例核對六類異常。位置不存在回報 `VAULT_MISSING`；搬遷收到錯誤 ID 回報 `VAULT_ID_MISMATCH`；未選定的多候選回報 `MULTIPLE_CANDIDATES`；反向索引缺失或不匹配分別有 `PROJECT_LINK_MISSING` 或 `PROJECT_LINK_MISMATCH`，缺失的本地 State 也不隱藏有效的 Handoff。實際 Windows DACL 拒絕讀取 Vault 身份時，CLI 回報 `READ_DENIED` 並保留兩份可讀的 Repository 記憶。分歧副本回報 `REPLICA_CONFLICT`，錯誤身份的副本為 `REPLICA_UNVERIFIED`。

Vault 缺失時原位置維持缺失。錯 ID、DACL 拒絕與副本唯讀比較有前後檔案比對，覆核後的明確選定才可更新 Registry。DACL 測試只對臨時身份檔操作，最後核對完整原 DACL 與檔案 bytes。八項相關測試通過。

### T06 Vault 搬遷（2026-12-01）

在 Windows 10 先保存時的 Registry、Manifest、Vault 檔案及兩份恢復來源作為比對基準。將 Vault 移至新目錄後，原位置回報 `VAULT_MISSING`。以 CLI `vault relocate` 指定既有 Vault ID 及新路徑，Registry 選定新路徑並保留原 checkout grant。之後 `recover` 回報 `RECOVERED`，Project／Vault／Memory ID、Manifest、Vault 檔案與來源證據一致。另有錯誤 Vault ID 拒絕改寫 Registry 的案例，兩項測試通過。

### T05 自動 Binding（2026-12-01）

在 Windows 10 的已授權合成 Repository，分別從 `src/模組` 與 `docs/examples` 直接執行 `uaml --registry … --json resolve`。兩次均從標準輸入 EOF 以退出碼 0 完成，回傳與根目錄相同的 Project、Vault／Memory ID、Vault 路徑及存取狀態。命令只收到 Registry 路徑，所選 Vault 路徑來自 Registry。接著恢復兩份已通過 checkpoint 核對的來源，驗證前後所有合成檔案 bytes 一致。另有未授權 checkout 的拒讀案例，兩項相關測試通過。

### T04 本地 Repository 恢復（2026-12-01）

在 Windows 10 build 19045、Python 3.12.10、Git 2.42.0.windows.2 執行本地複製與恢復驗收。合成來源先對本機 bare remote 建立追蹤，再保留一筆未推送的 commit、同時 staged 與 unstaged 的 `app.py`，以及未追蹤的 `新工作.txt`。獨立複本使用新 Vault 路徑和 Registry，明確重新授權後核對本地遷移預檢與 `uaml --json recover`。

UAML 回報 `MIGRATION_CHECKED`、`RECOVERED`。Git HEAD、snapshot、index 中的 staged bytes、未追蹤正文及未推送 commit 均保留。Git 分類分別為 `MM` 與 `??`，遠端新鮮度為 `unknown`。唯讀操作前後核對合成來源、複本、Vault、Registry 及 Git metadata 的所有檔案 SHA-256。兩項相關測試通過。

### 真實 Codex CLI 與跨機前置驗證（2026-12-01）

測試版本為 `b2dbd96`。主機為 Windows 10 Pro build 19045、x86_64、Core i7-10700F、Python 3.12.10、PyYAML 6.0.3、Git 2.42.0.windows.2、UAML 0.1.0.dev0、Codex CLI 0.163.0。所有操作使用臨時 Repo、Vault、Registry 與合成資料。Codex 以 `exec --ephemeral --ignore-user-config --sandbox read-only --json` 開新對話。原生 shell 的 `git --version` 探測被政策攔下。對話透過本次啟用的本機 stdio MCP 工具，在固定的 fixture 檔案範圍內呼叫真實 UAML CLI；工具只提供指定的唯讀命令。

#### T15 普通對話、精簡恢復與搜尋

Vault 有 200 篇各 84 KiB 的合成筆記，Handoff 包含長篇歷史及唯一的下一步標記。三次獨立對話依序回答普通 Python 問題、執行一次 `recover --compact` 和一次 `knowledge search`。受測合成 Git HEAD 為 `73aaaaca64fae5da6b0f82d8ffe39a0046a916e2`，snapshot 為 `129ec8b0-970e-42b3-8b9f-7b67adf84ac1`。每段前後核對 Repo、Vault 和 Registry 的 250 個檔案，內容及檔案集合均一致。

| 操作 | 讀取知識檔／bytes | UAML 讀取總 bytes | 送入對話的 UAML JSON bytes | UAML 耗時 | 整段對話耗時 | 輸入 token（其中快取） | 輸出 token |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 普通 Python 問題 | 0／0 | 0 | 0 | — | 5.52 s | 15,547（12,416） | 30 |
| 精簡恢復 | 0／0 | 230,333 | 9,990 | 614.7 ms | 10.73 s | 49,906（42,624） | 125 |
| 知識搜尋 | 196／16,777,217 | 16,783,367 | 17,693 | 1,139.3 ms | 14.30 s | 50,903（43,520） | 129 |

- 普通對話 `01a23206-e066-7e10-b984-6c8eb27111c9` 未呼叫 UAML。上表的讀取量以 UAML 的 Python 讀取介面為準，未追蹤 Git 子程序與實體磁碟。token 為 Codex 各段 `turn.completed` 的整段用量，包含對話設定、工具及推理。
- 恢復對話 `01a23206-f65a-7f23-8047-9e981fe2cd0c` 回報 `RECOVERED`、已截斷及正確的下一步 `fixture-next-95807f5cf534`。State SHA-256 為 `8939f88b134e29ef42ebda91bb6d0633f24109f411437394ab6534b107d2508d`，Handoff 為 `91dbfb096f30532566ceb7e67d8274894f3eef28cceb96f9a6d3735114305497`。
- 搜尋對話 `01a23207-20ae-7b71-beb6-c6a86c95f4bb` 回報 `DEGRADED`、五筆結果及 `SCAN_LIMIT`。讀取量為 16 MiB 加一個判定用 byte。本次量測的範圍為 Windows 10 上的真實 Codex CLI 與本機 fixture。

#### T08 另一專案的真實 Codex 讀取

合成專案 A `774cbecf-5342-4cdd-97df-62398c688a01` 寫入一篇 verified 筆記，附上實際 Python 環境探測結果 `Windows AMD64 3.12.10`。專案 B `2f1ebde6-372e-4b05-a0d0-d0b7cc03e3c7` 另行取得 `read` grant。新開的 Codex 對話 `01a23207-f4e1-72b2-b5e9-be3af9025b26` 只呼叫一次依 Windows／x86_64／Python 3.12.10 篩選的 `knowledge search`，取得唯一結果 `01d827ac-1eed-454a-98ab-cd1299e03909`。回覆正確引用來源專案、適用平台、精確版本、驗證結果及 SHA-256 `d489a3fde3fa48506a3dde8b1c179848266e90ad7fa9220ddee58ba5ae61adbe`。查詢前後 78 個檔案的集合及 SHA-256 一致。

#### T02 暫緩

- T02 依本輪範圍暫緩 Claude Code。後續取得可登入環境後，完成 Codex → Claude Code → Codex 三段及三份快照。兩段真實 Codex 對話的歷史證據見下方 T01。

### T03 GitHub Clone 與 Windows 11 恢復（2026-12-01）

來源為 Windows 10 Pro build 19045（x86_64），以 UAML 0.1.0.dev0、Python 3.12.10 和 Git 2.42.0.windows.2 保存合成快照、套用 bytes 保護規則，將記憶提交 `496c4aab8bb11cb24d87e15a8b42b99b896a4e2b` 推送到 `codex/t03-windows-20261201`。來源的 `migration check --mode github` 回報 `MIGRATION_CHECKED`。

目的地為全新 GitHub-hosted Windows 11 build 26200 ARM64 虛擬機，使用 Python 3.12.10 和 Git 2.56.1.windows.1。runner 從 GitHub 以 `core.autocrlf=true` Clone 已推送的記憶，另外下載合成 Vault 壓縮檔並解到新路徑，以獨立 venv 安裝 UAML。Registry 及 grants 由目的地重建。依序觀察 `REGISTRY_MISSING`、`VAULT_REGISTERED`、`CHECKOUT_UNTRUSTED`、`TRUSTED`、`RECOVERED`、`VALIDATED`、`MIGRATION_CHECKED`。[Windows 11 執行紀錄](https://github.com/Zimkjdv/universal-agent-memory-lite/actions/runs/46671280879/job/142726867177)

來源與目的地的 Project ID `68b54436-59db-4d42-b530-d7e5913ab3fe`、Vault ID `040e079a-09cd-4d2f-bed8-37b911fa3c32`、Memory ID `e43a615f-476a-4908-baea-9540e0547117`、snapshot `60271b8f-e507-4608-83fa-27f8a9b4b954` 及下表四檔 SHA-256 全數一致。精簡恢復找到已保存的 `fixture-t03-next` 且兩份記憶均通過 checkpoint 核對。唯讀驗證前後的 Registry／Vault 內容一致，目的地 Git 工作樹乾淨。

| 來源檔 | SHA-256 |
| --- | --- |
| `.uaml/project.yaml` | `90899c4c9ce11a5a69a870b4e45ca6c4f2f72ecf7ba27d5347980cb084e030cb` |
| `docs/memory/HANDOFF.md` | `83a350c193a6d041756c5f42ac9598c1c8c1e0929d566b897fc262c872b20d8a` |
| `docs/memory/PROJECT-STATE.md` | `74abde6915b1cb5b2382926695c85c382da8e34cacab60052d9aaedc0b23e733` |
| `docs/memory/checkpoint.json` | `54744f0f5cad8fd0c622dafc87204c970e751bcc5bcb591ce52760364186e3b5` |

### T01 真實 Codex CLI 新對話（2026-11-14）

Windows 10 build 19045、Codex CLI 0.163.0、UAML 0.1.0.dev0、Python 3.12.10、Git 2.42.0.windows.2。使用臨時 Repo、Vault 與私有 Registry，安裝經 hash 確認的 Codex 手動入口及 `AGENTS.md` 引用。使用兩次獨立的 `codex exec --ephemeral`，第二次只提示恢復與回報欄位，未提供任務內容、前一段回覆或雜湊。兩次皆回報既有 `AGENTS.md` 中的驗證值 `fixture-rule-70207b9f`。

第一次 `01a1d5dd-1779-7153-8175-5c6cde119d3a` 讀取入口與共用流程，觸發 `checkpoint --agent codex`，回報 `CHECKPOINT_SAVED`，snapshot 為 `04daddce-4226-4e04-8bd5-c896967640a2`。第二次 `01a1d5dd-6329-71d1-96a5-c646345c9098` 讀取相同入口，觸發精簡恢復並核對當前 Git。回報 `RECOVERED`、`main`、HEAD `63aff1d18b5ed5ea00c5239665af359577ffdf7b` 與相同 snapshot。回覆辨識出未完成的 `finish synthetic parser 5b427393`、缺少合成 fixtures 的阻礙，以及新增 fixtures 的下一步。恢復前後核對 Repo／Vault／Registry 的所有檔案及 SHA-256 均相符。

| 來源 | SHA-256 |
| --- | --- |
| `docs/memory/PROJECT-STATE.md` | `392ffe89bb7b565a1d97ffcb30f86d5ce75c5d6e17e09223e3b76d69c0e83d85` |
| `docs/memory/HANDOFF.md` | `1467fd605b42aa0e64bbb664ab8fa8228bb1ac505a2d55e904a71a16bd71b576` |

直接 shell 試跑讀取 fixture 路徑時被 Windows sandbox 拒絕。對話驗收改用執行期間臨時啟用的本機 stdio MCP fixture，呼叫相同 UAML 保存／精簡恢復函式及 Git；第二段工具只提供讀取。T01 對話層在上述條件下通過；原生 shell 路徑此次受阻，桌面及 Windows 11 尚未執行。此 fixture 為此次驗收工具，日常 UAML CLI 安裝流程維持原有依賴。[OpenAI Docs 的非互動模式](https://learn.chatgpt.com/docs/non-interactive-mode)

2026-12-01 在 Windows 10 以 Codex CLI 0.163.0 啟動兩次獨立的唯讀原生 sandbox 探測。PowerShell 相對路徑報找不到檔案，絕對路徑探測實際收到拒絕存取。結果維持 T01 部分通過，Windows 11 桌面及原生 shell 仍待取得。探測使用合成 Handoff 與該次啟動的 sandbox 設定。[Codex Windows 沙箱設定](https://learn.chatgpt.com/docs/config-file/config-reference)

### T11 實際終止 checkpoint 程序（2026-11-14）

在 Windows 10 build 19045 執行 `python -m unittest -v tests.test_checkpoint_process`。子程序透過 CLI 執行實際寫入，在公布待完成標記、State、Handoff、checkpoint 或完成 journal 後暫停，由父程序終止。五個階段都驗證 `recover --compact` 回報 `DEGRADED` 與同一 snapshot ID，並核對三個目標及備份的 SHA-256。若遺留的 lock 仍在，修復套用回報 `WRITE_CONFLICT`。測試確認持有者已終止並移出該 lock 後，以預覽的 hash 套用；每次都完成原 snapshot 並取得 `RECOVERED`。測試涵蓋程序終止，斷電與儲存裝置故障另需驗收。

### 其他儲存邊界

- 2026-11-14 於 Windows 10 build 19045 實測檔案佔用與唯讀屬性。排他控制代碼使恢復保留可讀的 State，回報 `FILE_IN_USE`。阻止替換的讀取控制代碼使 checkpoint 保留舊 Handoff 與待完成標記；關閉後使用原計畫成功修復。唯讀 Handoff 回報 `WRITE_DENIED`。相關 48 項測試通過。[Microsoft Win32 錯誤碼](https://learn.microsoft.com/en-us/windows/win32/debug/system-error-codes--0-499-)

- 2026-11-14 checkpoint 中斷案例涵蓋第一檔前失敗、journal 完成後標記清理失敗、更換 Registry、其他 journal、舊 journal、標記損壞、linked worktree 隔離及 compact CLI 診斷。測試使用合成資料及故障注入。

- 2026-11-14 私有交易資料案例涵蓋 Everyone 可讀父目錄下的新子目錄與各個 artifact、既有不安全備份目錄、暫存檔權限故障與 Unix 舊版 0755 子目錄相容性。Windows 10 本機 247 項通過、2 項 POSIX 專屬案例跳過。

### T15 合成資料量測（2026-11-14）

在 Windows 10 build 19045、Core i7-10700F、約 64 GiB RAM、Python 3.12.10、Git 2.42.0.windows.2 執行 `python -m tests.test_efficiency -v`。每篇 84 KiB，另有長篇 Handoff 與一份位於 UAML 知識區外的合成筆記。

| CLI 操作 | 知識檔案讀取次數 | UAML 讀取知識 bytes | UAML 讀取總 bytes | UTF-8 輸出 bytes | 單次耗時 |
| --- | ---: | ---: | ---: | ---: | ---: |
| `recover --compact`，Vault 有 190 篇 | 0 | 0 | 184,573 | 9,193 | 312 ms |
| `knowledge search`，190 篇匹配 | 190 | 16,343,040 | 16,347,486 | 17,981 | 1,181 ms |
| `knowledge search`，200 篇且超出 byte 預算 | 196 | 16,777,217 | 16,781,663 | 18,148 | 1,184 ms |

恢復在 32 KiB 內保留長篇末尾的下一步。搜尋回傳五篇有截斷標記的候選摘錄。超出 16 MiB 時搜尋僅多讀一個判定用 byte，回報 `DEGRADED` 與 `SCAN_LIMIT`。測試逐檔核對前後 hash，並確認未讀取知識區外筆記。表中的讀取量來自 UAML Python 讀取介面，未包含檔案系統快取、Git 子程序或實體磁碟流量。耗時為同一台電腦直接呼叫 CLI 入口的單次量測。T15 的真實 Agent 普通對話、token 與實際載入量仍待測量。

- 2026-11-07 新增 20 項原生入口案例：唯讀預覽／零 Vault 讀取、原文／BOM／CRLF／備份權限、CLAUDE 匯入不複製規範、Agent 條件、冪等、原檔／依賴／備份位置變動、手動入口必要性、override、標記／fence／comment、假秘密、hard link、大小預算、未核准、備份 ACL、中斷續做、備份時人工改動、CLI，以及實際 Windows DACL／Unix mode／file identity 保留及短寫入故障注入。這些是程式層安全與契約測試，不是 T01／T02 實機接管通過證據。

- 2026-11-07 新增 13 項私有 home 測試：新 Registry 初始化、既有目錄／重複 init 拒絕、不變父目錄、缺失祖先、權限失敗、未確認權限、目錄／檔案建立競態、Repo 邊界、CLI、原生 Windows Everyone 父授權不繼承、Unix 0700，以及離線 checkpoint。平台專屬案例在其他 OS 明示 skip；不替代 Windows 11 實機證據。

- worktree、detached HEAD、無 HEAD、shallow clone、merge conflict、submodule 邊界。
- 中文／空白／長檔名、大小寫別名、CRLF、junction/symlink 越界。
- Windows ACL、檔案佔用、未知／損壞 Registry。
- 兩 Agent 同時更新知識／Binding／Registry；同時精確去重新增。
- 活程序持鎖超時但未死亡，不得誤刪鎖。
- Obsidian 人工修改後嘗試復原，不得覆蓋新成果。
- 索引遺失可由 Markdown 重建；不完整索引不能認定無重複。
- 任何寫入失敗都不回報完整成功；部分成功逐項說明。

## 不可替代的證據

T01/T02 必須使用真實 Agent 對話；CLI 單元測試不等於接管成功。T03 必須有真正隔離的第二環境，改資料夾名稱不算。Windows 原生實測不能被 WSL 或 Linux CI 取代。

T15 的 32 KiB 摘要與五篇候選是待批准預算；應記錄資料集大小與硬體，不捏造未量測效能。不得為通過而刪案例、放寬需求或隱藏錯誤。
