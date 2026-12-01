# Changelog

記錄已發生的變更；計畫中的功能請見 [Roadmap](ROADMAP.MD)。日期使用 Asia/Taipei。

## [Unreleased]

### Fixed — 2026-12-01：稽核 wheel 完整入口

- 離線安裝前逐一核對 wheel 入口名稱、大小寫及目標與專案宣告，並拒絕額外入口群組或繼承預設值。

### Fixed — 2026-12-01：Knowledge 掃描目錄一致性

- Knowledge 目錄在掃描期間被替換或修改時，停止掃描並捨棄已收集結果，避免混用目錄的內容。

### Fixed — 2026-12-01：遷移需完整 Git attributes 證據

- GitHub 遷移預檢檢查 NUL 分隔的 checkout attributes 回應完整性與唯一性，區分證據缺漏及實際轉換設定。

### Fixed — 2026-12-01：交付指紋前再核對 Git 狀態

- Git 回報可用指紋前會再比對 porcelain 狀態。即使 HEAD 相同，工作樹或索引狀態變動也回報 GIT_CHANGED_DURING_OBSERVATION。

### Fixed — 2026-12-01：初始化鎖定 Registry 選擇

- project init 在 Repo 與 Vault 鎖內持有同一 Registry 的修改鎖，避免綁定與首份 checkpoint 寫入途中切換 Vault。

### Fixed — 2026-12-01：覆寫驗證讀取檔案身份

- 覆寫及發布驗證在讀取前後核對檔案描述元與路徑身份、大小及時間戳；替換或變動時停止。

### Fixed — 2026-12-01：確認 wheel 發布身份與標記

- 離線安裝前確認 wheel 檔名與 metadata 目錄屬於同一個專案版本，且 WHEEL 宣告預期的 py3-none-any 及純 Python 安裝方式。

### Fixed — 2026-12-01：原生 Agent 入口註解檢查

- 原生入口預覽拒絕順序錯亂或互相重疊的註解分隔符，並將 fenced code 內的示範字元與正文分開處理。

### Fixed — 2026-12-01：Knowledge 回傳前重驗授權

- Knowledge get/search 在輸出內容前重新核對讀取權限、已選 Vault 與版本收據，若讀取中撤銷授權或切換 Vault 即捨棄結果。

### Fixed — 2026-12-01：權限稽核目錄與上限

- 唯讀權限稽核計入超出上限的連結或不符合類型的目錄，並核對已列舉的 artifact 目錄身份，再稽核目錄及子項。

### Fixed — 2026-12-01：偵測 Git 指紋讀取競爭

- Git 指紋核對開啟的檔案與觀察到的 worktree 路徑，遇身份或內容變動時保留狀態及診斷。

### Fixed — 2026-12-01：核對待發布暫存檔

- 儲存發布前核對同目錄暫存檔的檔案身份與雜湊。若暫存路徑已換成其他檔案，停止發布且保留該檔。

### Fixed — 2026-12-01：驗證 wheel RECORD

- 發布驗證在離線安裝前核對 wheel RECORD 的完整清單與每個檔案的雜湊和大小。支援 SHA-256、SHA-384 與 SHA-512。
- 完整離線安裝測試使用獨立的 15 分鐘上限。若逾時，驗證器會保留最後一段測試進度。

### Fixed — 2026-12-01：Knowledge 適用名稱等價比對

- Knowledge 去重與搜尋共用 Unicode 正規化與大小寫折疊。版本與條件保留精確差異，既有筆記維持原文。

### Fixed — 2026-12-01：精簡復原保留來源證據

- 最小 8 KiB 的復原輸出先保留來源及 Git 證據，並在預算內附上診斷與省略統計。

### Fixed — 2026-12-01：確認私有儲存類型

- 權限稽核以實際檔案類型確認私有儲存配置。錯置為目錄的 Registry、特殊檔與連結會標記為未驗證。

### Fixed — 2026-12-01：保留 Git 路徑原文

- Git 根路徑只去除輸出換行。若狀態含無效 UTF-8 檔名，保留狀態顯示並回報無法建立指紋，以免讀取其他路徑。

### Fixed — 2026-12-01：原子發布寫入鎖

- 寫入鎖先在同目錄寫妥並同步擁有者資料，再原子發布。準備失敗時清理暫存檔。

### Fixed — 2026-12-01：Knowledge 搜尋的 Unicode 等價比對

- 文字、OS、架構及元件名稱比對支援 Unicode 等價表示。搜尋不改寫原始筆記或版本，無有效搜尋詞時在掃描前回報錯誤。

### Fixed — 2026-12-01：Git 觀察期間核對參照

- Git 觀察完成後重驗 HEAD、分支及 upstream 名稱。發現變動時停止保存，恢復則保留可核對的記憶並回報降級。

### Fixed — 2026-12-01：Knowledge 發布與 Vault 選擇序列化

- 新增、提案套用與替代發布在 Repo、Vault 鎖之外持有 Registry 修改鎖，避免其他合作程序在發布期間改變同一 Registry 的 Vault 選擇。

### Fixed — 2026-12-01：明確撤銷 checkout 授權

- 新增 project untrust，撤銷目前 checkout 在指定 Registry 的 Vault 與 Knowledge 授權。重複執行為唯讀結果，Repo 記憶與其他 checkout 的授權保留。

### Fixed — 2026-12-01：拒絕 Windows 保留裝置路徑

- 可攜路徑在所有平台檢查 Windows 裝置名稱，涵蓋含副檔名、上標數字和 console 別名。

### Fixed — 2026-12-01：覆寫前核對目標檔案身份

- 準備覆寫前及發布前核對目標檔案身份與原始 hash。遇到連結或新替換的檔案時保留現有內容。

### Fixed — 2026-12-01：離線安裝驗證使用固定套件副本

- 先建立受限大小的 wheel 與 sdist 暫存副本，內容核對、安裝及回報 hash 使用相同副本。測試結束後再次核對檔案。

### Fixed — 2026-12-01：Knowledge 副本比較的交易一致性

- Knowledge 副本比較拒絕待完成交易，並確認掃描期間的收據沒有變動。選定副本仍可依原計畫補完後重新比較。

### Fixed — 2026-12-01：Git 觀察失敗時保留已保存記憶

- recover 和精簡恢復在 Git 工作樹觀察失敗時保留 hash 核對通過的記憶，回報 Git 診斷與未確認的提交關係。移機預檢要求當前 Git 觀察。

### Fixed — 2026-12-01：Agent 適配入口的路徑邊界

- 手動入口與原生引用拒絕連結或轉向的 .uaml/adapters 路徑，原生備份目錄與鎖也採用一般路徑檢查。

### Fixed — 2026-12-01：建立目標已存在時拒絕讀取

- 只建立模式遇到既有檔案或連結時直接回報衝突。競態中出現的目標仍由原子發布步驟保護。

### Fixed — 2026-12-01：合作鎖清理的檔案身份核對

- 清理前核對鎖檔仍為原本建立的一般檔案，再以有界讀取比對 token。身份改變或出現連結時保留檔案。

### Fixed — 2026-12-01：發布套件的原始內容核對

- 核對 wheel 模組與 sdist 來源檔的原始 bytes，並拒絕預期外的套件檔案與非標準封裝路徑。sdist 排除 docs/memory 專案記憶。

### Fixed — 2026-12-01：Windows 大量 Git 變更的指紋檢查

- 將 index 查詢拆成 Windows 可處理的命令列批次，保留 Git 原有路徑與 stage 的排序。超過 2,048 個變更路徑時保留變更清單，內容指紋標為未確認。

### Fixed — 2026-12-01：初始化衝突的預先檢查

- project init 在持有 Repo 與 Vault 鎖時，再核對選定 Vault、身份檔原文及全部目標。如果互動期間出現現有工作或 Vault 身份變動，停止在發布 manifest 和反向索引之前。

### Fixed — 2026-12-01：Knowledge 寫入與授權變更的並行控制

- Knowledge 新增和提案套用先取得 Repo 鎖，再取得 Vault 鎖，與知識替代一致。發布期間，同 checkout 的 trust、checkpoint 與 Fork 等合作操作會回報衝突。

### Fixed — 2026-12-01：私有計畫與 journal 路徑

- Registry home 及私有計畫、payload、journal 的讀取會拒絕轉向目錄與多重硬連結。移機預檢也使用相同檢查。CLI 保留明確設定的路徑供檢查。

### Fixed — 2026-12-01：Vault 身份與交易檔路徑

- 已註冊 Vault 根目錄改成連結時要求重新定位。身份檔、Vault 合作鎖、Knowledge 待完成標記及完成收據都拒絕連結路徑。知識替代在發布前檢查收據路徑。

### Fixed — 2026-12-01：移機預檢使用一致的記憶證據

- 移機預檢的檔案 hash、內容檢查及 Git 比較取自同一次恢復。回傳前重驗四個記憶文件及 pending checkpoint，偵測到變動時要求重驗。

### Fixed — 2026-12-01：JSON／YAML 的 Unicode 和巢狀格式檢查

- 拒絕鍵或值中的孤立代理碼位，並限制 JSON／YAML 容器深度。格式不合法時回報 MEMORY_CORRUPT，恢復仍保留有效的來源。

### Fixed — 2026-12-01：Repo 記憶檔案邊界

- Repo 的 Manifest、State、Handoff、checkpoint、合作鎖與移機規則路徑在存取前檢查一般檔案及父目錄。工具會拒絕轉向與多重硬連結，即使目標仍在同一 Repo。待完成標記與舊版 Git 目錄內標記也檢查檔案類型。

### Fixed — 2026-12-01：Fork 切換身份前驗證完整性

- 切換 manifest 前重驗三個新記憶檔、目標 Vault 身份與反向索引。切換後再核對整組資料，兩個階段發現改動都回報衝突並保留人工編輯及原計畫。

### Fixed — 2026-12-01：Vault 反向索引檔案邊界

- 讀取與建立 PROJECT.md 前檢查 Vault 內父目錄及檔案，拒絕連結、reparse point、多重硬連結與非一般檔案。授權、初始化、副本、Fork 及驗證共用這項限制。

### Fixed — 2026-12-01：寫入前檢查 Knowledge 目錄容量

- 新增、提案與知識替代在準備或寫入前核對目錄項與總 bytes 上限。超出時回報 KNOWLEDGE_CAPACITY，保留原 catalog。替代交易逐步檢查兩份 payload 的發布順序，避免中間狀態無法掃描。

### Fixed — 2026-12-01：移機預檢固定 Git 基準

- 以開始時觀察的提交核對記憶檔、已提交規則和本機 upstream。回傳前再次核對 Git 參照，發現移動時要求重驗。

### Fixed — 2026-12-01：checkpoint 完成前核對整組檔案

- checkpoint 和 repair 在 journal 標記完成前重驗 Binding、State、Handoff 與 checkpoint。若較早發布的檔案已被其他程序改寫，保留人工修改、原 journal 與待完成標記，並回報衝突。

### Fixed — 2026-12-01：共用 checkout 授權快照

- Knowledge 授權、副本比較與恢復沿用 Resolver 驗證的同一份 checkout manifest。匯入在鎖內重新核對 project 與 Vault，副本選擇使用鎖內實際比較的 project 身份。

### Fixed — 2026-12-01：Git 工作樹指紋的讀取邊界

- 指紋只讀取一般檔案，並拒絕連結、reparse point、非一般檔案與轉向的父目錄。Git 仍列出變更，內容指紋標為未確認。
- 每次內容讀取使用單檔上限和總剩餘預算中較小的值。只多取一個判定 byte，超限即停止。

### Fixed — 2026-12-01：Vault 身份與版面配置一致性

- 解析 Vault layout 與核對身份 hash 使用同一份原文。核准中途若身份檔的原始 bytes 有變化，停止授權。此檢查也適用於副本比較。

### Fixed — 2026-12-01：Knowledge 筆記檔案邊界

- 單篇讀取、匯入比對與目錄掃描在開啟筆記前拒絕 symlink、多重硬連結、Windows reparse point 及非一般檔案。掃描回報不完整，並保留其他可安全讀取的結果。

### Fixed — 2026-11-21：checkpoint 與唯讀 Git 目錄相容

- 新 checkpoint 將暫時標記寫入專案 .uaml/checkpoint-pending.json，成功後清除；保留原 journal／payload 及 worktree 隔離。
- 既有 Git 目錄內的標記繼續由原交易修復；兩個位置同時存在標記時回報 CHECKPOINT_MARKER_CONFLICT，供人工核對。
- 補正 Windows CI 測試輔助函式：保存臨時 Git 目錄與每個子項的 owner／DACL，逐項直接還原，避免自動繼承加入父目錄授權；新增舊式明確 ACL 的重現案例，逐項核對完整權限及檔案內容。

### Fixed — 2026-11-21：知識提案安全重試

- 同一提案重試時，核對目前筆記等於完整 after payload，並以原 before hash 還原審閱時的目錄證據。確認後回報 KNOWLEDGE_ALREADY_APPLIED，保留原 revision 與備份。
- write grant、計畫／payload hash、checkout／Vault 及其他知識的變更仍會檢查。

### Fixed — 2026-11-21：Knowledge 目錄授權範圍

- 知識讀寫與明確副本比較會先檢查 Knowledge 根目錄及其 Vault 內父目錄。junction、symlink、其他 reparse point 或一般檔案會回報 UNSAFE_PATH，阻擋被轉向的筆記內容讀取。

### Fixed — 2026-11-21：寫入前的文件大小檢查

- 安全寫入先確認 UTF-8 bytes 未超過 256 KiB，再建立目錄、備份與暫存檔，超限時保留原目標。
- checkpoint 與知識替代先檢查新增 metadata 後的文件大小，通過後才建立私人 payload；恰好達到上限的內容仍可讀寫。

### Fixed — 2026-11-21：YAML／JSON 純量解析

- YAML 日期與時間保留字串，手動省略 timestamp 引號後仍可保存。JSON／YAML 拒絕 NaN、Infinity 及指數溢位等非有限數值，回報 MEMORY_CORRUPT。

### Fixed — 2026-11-21：恢復快照一致性

- recover 在回傳前重新核對 Manifest、checkpoint 與已讀取來源的 hash。讀取期間有變更時回報 MEMORY_CHANGED_DURING_READ，清除本次來源結果，供下一次恢復重新取得。
- validate 的章節與完整性檢查使用同一份已恢復正文，確保檢查結果對應回報的來源 hash。

### Verified — 2026-11-14：checkpoint 程序終止後的修復

- 實際終止 checkpoint 子程序，驗證五個公布階段的診斷、前後檔案 hash、鎖防護與原快照補完。安裝指南補上已終止程序的遺留鎖處理方式。

### Fixed — 2026-11-14：Windows 檔案佔用診斷

- 恢復與安全寫入可辨識 Windows 分享／鎖定衝突 `FILE_IN_USE`，實際權限拒絕保留讀寫方向。檔案釋放後可使用既有 repair 完成待處理 checkpoint。

### Fixed — 2026-11-14：大型知識搜尋的讀取上限

- 知識搜尋在讀取時就套用 16 MiB 預算，並計入格式錯誤的筆記。超出時最多多讀一個判定用 byte 並回報 `SCAN_LIMIT`。
- 加入可重現的 T15 合成資料測試，記錄讀取量、輸出、耗時與資料完整性。

### Fixed — 2026-11-14：私有交易資料權限

- checkpoint journal、原文備份、Fork／知識計畫與原生入口備份使用受限目錄，寫入正文前先驗證暫存檔的權限。
- 遇到權限風險或無法核對時停止寫入。Unix 舊版唯讀群組／其他權限的子目錄可沿用於已驗證的私有 home。

### Fixed — 2026-11-14：checkpoint 中斷防護

- 私有 journal 準備完成後，先在該 checkout 的 Git 目錄公布待完成 snapshot ID，再更新記憶檔。recover／validate／migration 回報待完成交易，換用 Registry 也不能啟動另一筆 checkpoint 或 Fork。
- repair 依原 journal 核對 after-image 及目標 hash。若只剩標記清理，原檔與已完成 journal 保留；既有 v2 journal 仍可修復。

### Fixed — 2026-11-07：原生引用的權限保留

- 既有原生指令檔改為核對 file identity／原文後只追加，保留原 ACL／mode，避免整檔替換繼承較寬的父目錄權限；新檔仍為 create-only 原子公布。
- 原文先備份，短寫入明確失敗，保留原始前綴並拒絕半段標記的自動續做；文件明示追加不保證 crash-atomic。
- 新增原生 Windows DACL／Unix mode／file identity 保留及部分追加故障注入案例，共 20 項原生入口測試。

### Added — 2026-11-07：第五輪優先項目 3

- adapter --native：獨立唯讀預覽及明確 hash 套用原生 AGENTS.md／CLAUDE.md 條件式短引用；共享流程維持單一來源。
- 新 CLAUDE.md 明示匯入共享 AGENTS.md，避免原生載入規則遮蔽原有規範；Codex root override 存在時拒絕自動追加。
- 保留原始 bytes／BOM／換行，先保存受限私有原文備份，重新核對依賴／原檔／計畫後逐檔追加；相同引用冪等，中斷以新預覽續做。
- 自訂／重複／不完整或 fenced 標記、未閉合 Markdown、連結、憑證、超限、變動及未確認備份權限均拒絕；18 個新案例，不自動修改真實專案規範或全域設定。

### Added — 2026-11-07：第五輪優先項目 2

- registry init 明確建立全新的私有 Registry home；register 與離線 checkpoint 首次建立 home 時共用保護。
- Windows 在 CreateDirectoryW 當下套用受保護、可繼承的使用者／SYSTEM／Administrators DACL，檢查 persistent ACL 支援並重新讀取驗證；Unix 使用 0700 並核對 owner／mode／extended ACL。
- 既有目錄不改權限、不當成已強化；建立競態、未確認 ACL 或失敗均停止私人 payload 寫入，保留空目錄供檢查。
- 新增 13 案例，含真實 Windows Everyone 父目錄授權與子檔繼承，以及無 Registry 的 checkpoint。

### Fixed — 2026-11-07：第五輪優先項目 1

- 一般 recover 與 compact／validate／migration 統一共用有界提交歷史證據，避免記憶提交的 self-reference HEAD 差異誤報過時。
- head_evidence 保留保存／當前 HEAD、分類及提交數；同一恢復中共用來源證據，不重複查詢。
- 逐筆歷史／merge parents 保留程式碼改動後還原的過時診斷；分岔、缺失、超限或未知 metadata 腳本不自動放行。
- 8 個新案例，並更新原本僅 migration 能解釋的記憶提交案例；不降低 Git／checkpoint／branch／內容檢查。

### Fixed — 2026-10-29：跨平台 Clone 驗證

- CI 發現遷移 fixture 的一次性 -c core.autocrlf 設定沒有保留到目的地，Linux 隨後正確偵測到 dirty worktree。
- 改用 clone --config 持久設定並驗證目的地值；新增目的地設定改變後仍須要求審查的回歸案例，保留原 byte／hash 驗收要求。
- Windows runner 的 TEMP 可能是 8.3 短名稱；測試 Workspace 統一 canonical 根目錄，使 mock 與正式 Registry 的已解析路徑一致，保留私人 Vault 拒讀／不可讀副本斷言。

### Added — 2026-10-29：第四輪優先項目 3

- 明確的 sdist 文件／測試／示範 manifest、SPDX MIT／license-files、project URLs 與可選 dev 建置依賴。
- verify_distribution.py：artifact 路徑／inventory／metadata／license／entry point 檢查，在獨立 venv 離線安裝、驗證來源並執行示範及完整測試。
- Windows／Ubuntu × Python 3.11／3.12 CI，官方 Actions 固定 SHA、唯讀內容權限，不持久保存 checkout 憑證。
- 5 個 artifact 防護／依賴比較案例及發布前檢查表；未建立 release、tag 或 PyPI 上傳。

### Added — 2026-10-29：第四輪優先項目 2

- migration check --mode github/local：唯讀檢查來源身份、checkpoint／章節、Git 保存差異、byte-exact HEAD、local tracking evidence、待完成 journal 及疑似已追蹤的私有 artifacts。
- --knowledge 只使用明確既有 grant；缺失／未完成／損壞／超限明示，不自動授權或建立替代 Vault。
- migration rules 預覽／hash 確認套用四檔的 -text 規則，保留既有 .gitattributes、index、全域設定；檢查 filter／encoding override。
- 新機定位與遷移指南；本地 bare remote 的 CRLF Clone／新 Registry／不同 Vault 路徑及 staged／unstaged／untracked 複製驗證。

### Added — 2026-10-29：第四輪優先項目 1

- registry audit：不依賴 Git 的本機 Registry／已知私有 artifacts 權限稽核，最多 1024 項。
- Windows 原生 owner／DACL／ACE 讀取與保守授權分類；Unix owner／mode／extended ACL 未確認診斷。
- 權限不足、未知 ACE、null／empty DACL、連結、多 hard links、巢狀或超限不誤報安全。
- 不讀正文、不改 ACL／設定、不建立 Registry；新增 10 案例，含真實 Windows Everyone grant fixture。

### Added — 2026-10-22：第三輪優先項目 3

- knowledge supersede 預覽、私有 before/after 計畫、完整 payload 路徑與明確 hash 套用。
- 雙向 supersedes／superseded_by、supersession_reason、revision／來源追蹤；保留正文、環境、證據與歷史鏈，不自動合併。
- Repo／Vault 鎖、完整目錄與 payload 檢查、備份、pending 標記、中斷續做及完成後冪等；人工修改拒絕覆蓋。
- get/search/validate --knowledge 拒絕未完成狀態，讀取前後收據檢查防止交易完成期間的混合結果。
- 單篇提案不可修改替代原因／關聯或復活 superseded 筆記。

### Added — 2026-10-22：第三輪優先項目 2

- adapter --agent codex/claude-code/all 預覽完整檔案；--apply --expect-plan 才建立獨立 Markdown 手動入口。
- 一份 WORKFLOW 共用恢復、核對、降級及事件驅動保存流程，Agent 入口只指定名稱與觸發條件。
- 目標／身份／模板 hash 與合作鎖防護，不同內容整批拒絕、相同檔保留；不修改既有規範、全域設定或權限。
- Codex／Claude 新對話指南、人工選配引用與實機驗收邊界。

### Added — 2026-10-22：第三輪優先項目 1

- recover --compact：預設 32 KiB、可調 8–64 KiB 的 UTF-8 JSON 輸出上限，包含排版與換行。
- 以來源 hash／完整性／Git 差異為基礎，優先保留任務、Blockers、下一步及風險，讀到長筆記末尾章節。
- 省略數量與章節截斷明示；不推論事實、不讀知識、不修改資料，保留既有完整 recover 介面。
- 10 個新增案例覆蓋實際 CLI bytes、Unicode／跳脫、缺失／過時、唯讀與完整介面相容性。

### Added — 2026-10-22：第二輪優先項目 3

- vault compare/select：已註冊副本的有界唯讀比較、機器可讀 hash、衝突及明確權威選擇。
- Resolver 比對已授權身份及本專案索引；知識操作額外比對授權 Knowledge，不在普通恢復時掃描知識。
- 本機 replica_resolutions 綁定專案、候選及比較 hash；內容改變使舊確認失效，register --select 不能略過分歧。
- 缺失舊路徑明示，不可讀／錯身份／損壞候選拒絕確認；不自動合併、同步、刪除或建立替代 Vault。
- 14 個新案例覆蓋比較、CLI、授權、過期確認、知識分歧及不變更原資料。

### Added — 2026-10-22：第二輪優先項目 2

- project fork 明確目標 Vault、私有計畫／原檔封存、hash 綁定預覽與套用。
- 新 Project／Memory ID、空白交接與反向索引，不讀取來源 Vault 或繼承私人知識／grant。
- 僅替換四個 UAML 管理檔；原程式碼與 Git index 保留；人工變更／Remote 變更／payload 竄改拒絕。
- Manifest 最後切換、中斷續做及完成後冪等；trust 與身份變更使用同一 Repo 合作鎖。

### Added — 2026-10-22：第二輪優先項目 1

- 唯讀 validate 與可選 --knowledge，集中回報綁定、記憶、checkpoint 與 Git 差異。
- 必填章節的非空／唯一檢查，排除程式碼區塊的假標題。
- 已授權的知識缺失引用、supersession 正反關係與循環檢查。
- 11 個驗證案例，保留部分可讀資料、不執行筆記、不修改或修復內容。

### Added — 2026-10-22：優先項目 3

- 新增時精確去重；相同環境的 Unicode/CJK 近似候選僅提議，需 review_hash 與明確保留旗標。
- 版本、OS、架構、前置條件先分組，保留否定詞，不自動合併不同條件記錄。
- knowledge propose/apply：本機提案、差異、payload hash、原檔 hash、整份目錄 hash、checkout／Vault 核對與原內容備份。
- 修訂必須保留來源／建立時間並遞增 revision；步驟或環境變更不能沿用 verified 舊驗證時間。
- 中文／否定／版本、雙程序重複新增、提案過時／竄改、手動修改與 CLI 測試。

### Added — 2026-10-22：優先項目 2

- knowledge add/get/search、單層有界 Unicode 檢索、環境與精確版本篩選。
- project trust --knowledge none/read/write，舊 grant 預設沒有知識權限。
- Knowledge Schema、verified 證據要求、來源／適用條件／hash 輸出與合成範本。
- 跨專案授權、唯讀搜尋、損壞與超限降級、秘密拒絕及 CLI 案例測試。

### Added — 2026-10-22：優先項目 1

- checkpoint journal v2 在寫入前保存可驗證 before/after payload。
- repair 唯讀預覽與明確套用；綁定 plan_hash、Project／checkout 身份與每個目標 hash，checkpoint 最後公布。
- 人工編輯、損壞 payload、遺留鎖與舊 journal 安全拒絕；已完成交易不得覆蓋後續內容。
- 復原、CLI 與拒絕案例測試；此項獨立 Commit／Push 後才開始下一項。

### Added — 2026-10-22

- Python CLI 雛形 `0.1.0.dev0`、本地隔離安裝方式與一次性示範。
- 嚴格 YAML／JSON 解析、UUID 與標準記憶路徑驗證、連結越界防護。
- Vault／Project 初始化、Registry 註冊與重新定位、候選選擇及 checkout 授權。
- 唯讀 Binding Resolver、Git 觀察與 State／Handoff 恢復，支援 JSON 與錯誤碼。
- 手動編輯 Markdown 後 checkpoint：更新快照、hash、備份、交易紀錄與中斷偵測。
- 隔離自動測試，涵蓋未授權 Fork、搬遷、未提交變更、過時內容、Windows junction、鎖與中斷。

### Changed — 2026-10-22

- `roadmap.md` 改名為 `ROADMAP.MD`，同步更新文件引用。
- 記錄使用者對部分 Phase 5 雛形的授權與實際範圍。
- 完整 MVP、共用知識、Agent 整合、自動修復與跨機驗收維持未完成。

### Added — 2026-10-18

- 建立 UAML 專案介紹及文件導覽。
- 保存 Phase 1–4 的研究、產品需求、架構與資料格式草案。
- 記錄 Repository–Vault Binding、Registry、checkout 授權與 Resolver 設計。
- 記錄安全更新、去重、過時記憶與異常中斷處理方案。
- 建立分階段實作計畫、16 項驗收規格及待批准決策清單。
- 研究引用固定 Obsidian Mind Commit，區分靜態分析、上游 CI 與未執行的實機驗證。

### Status

- `v0.1.0` 僅為目標版本，尚未發布。
- 已有 CLI、Registry、Resolver 與基本保存／恢復雛形；Agent 整合尚未完成。
- 已執行雛形自動測試；16 項正式端到端驗收尚未全部執行。
- Phase 5 的部分雛形已於 2026-10-22 獲授權；不是正式發布。
