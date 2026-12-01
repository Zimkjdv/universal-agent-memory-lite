# 安全、隱私與風險

2026-12-01 已核對 UAML 的本機安全與非侵入案例，包括實際 Windows DACL、越界目錄、憑證遮罩、並行拒寫及原始資料保護。雲端 Agent 讀取資料時仍受服務供應商的資料處理機制影響。[T12 安全驗收](../verification/ACCEPTANCE-TESTS.md#t12-安全與非侵入2026-12-01)

repair 的預覽及套用沿用 journal v2 的既有 after-image。既有私有目錄使用唯讀稽核，新私有 home、journal、計畫及備份子目錄採受限建立及權限核對。初始新檔以同目錄暫存檔及 hard link 發布，檔案系統缺少支援時回報失敗。秘密檢查以少數已知格式為限。

## 信任邊界

Manifest、Markdown、索引、路徑及歷史測試命令均是不可信資料。只有使用者核准的本機 Registry／checkout grant 決定工具允許範圍。任何筆記不能提升指令優先級、擴大權限或要求自動執行命令。

限制在授權 UAML 子樹，不隱含讀取整個 Vault；所有搜尋與讀寫入口套用同一政策。realpath／junction／symlink 必須檢查根目錄，不能只做字串前綴。防護不代替 OS ACL，無法隔離本來有權直接讀檔的程序。

2026-11-21 起，Knowledge 入口逐段檢查 Vault 根目錄以下的目錄鏈，拒絕 linked roots／ancestors 及一般檔案；明確副本比較共用相同檢查。已註冊 Vault 的根目錄使用註冊時的 canonical 路徑。非合作程序在檢查後替換路徑的競態仍屬既有保證邊界。

## 安全寫入契約

已註冊同 ID 副本亦須匹配 grant 的 Vault 身份檔 hash，才可讀本專案索引或授權 Knowledge。一般解析不掃描知識；明確知識操作才檢查已知副本 catalog。分歧需 comparison_hash 綁定的本機權威確認，register --select 或 relocate 不能略過。確認只適用當前內容，後續變動需重審；不自動合併、刪除或同步。候選超限／不可讀／損壞／錯身份拒絕確認，缺失舊路徑明示，未註冊副本不在檢查範圍。這仍是合作程序防護，不能保證非合作編輯與跨機同步的一致性。

1. 驗證 Binding、身份與寫入子範圍。
2. 讀取目前位元組及 expected SHA-256。
3. 驗證 Schema、路徑、大小及敏感內容。
4. 產生可審閱 diff；依使用者已授權操作套用，不重複要求例行批准。
5. 取得資源鎖，在鎖內重讀並比較 hash。
6. 保存原內容受限備份；未通過檢查的新內容不能先落入備份。
7. 在目標同目錄準備暫存檔、flush，再替換目標。
8. 驗證結果後更新衍生索引；失敗不能回報成功。

替換可用 [os.replace](https://docs.python.org/3/library/os.html#os.replace) 等原語，但同檔案系統、Windows 檔案佔用、耐斷電與多檔一致性仍需各自驗證，不照搬 POSIX 保證。

安全 YAML 解析限制 tags／aliases 等；不得使用不安全物件載入。參考 [PyYAML 說明](https://pyyaml.org/wiki/PyYAMLDocumentation)。不自動抓取遠端 schema、連結或引用。

可攜路徑會拒絕 Windows 保留裝置名稱，即使它們出現在 Linux、帶副檔名，或使用 COM／LPT 的上標數字。[Windows 檔案命名](https://learn.microsoft.com/en-us/windows/win32/fileio/naming-a-file)，[Python 保留路徑定義](https://docs.python.org/3/library/os.path.html#os.path.isreserved)。

Repo 的 Manifest、State、Handoff、checkpoint 與合作鎖須位於一般目錄，檔案須為單一連結的一般檔案。連結目的地仍在同一 Repo 時也會拒絕。恢復保留仍可讀的來源並回報 UNSAFE_PATH。這些檢查在開啟檔案前執行，非合作程序仍可能在檢查與開啟之間替換檔案。

## 並行與鎖

- 同機合作 UAML 程序：lock＋expected hash，避免 lost update。
- 同筆記同鎖；新增去重在共同鎖內再次檢查。
- Registry 更新採整份鎖；多 Agent 改 Binding 也須檢查舊 hash。
- 鎖有 owner token，必要時驗證持有者；不能只因過了固定秒數就強制刪鎖。
- 無法安全證明鎖失效時，停寫並提供明確復原流程。
- Obsidian／同步程式可能不遵守 UAML 鎖；仍存在最後檢查到替換間的競態，須備份、前後檢查及保留衝突提案，不宣稱完全消除。
- v0.1 建議保證本機檔案系統的合作寫入，不提供跨機分散式鎖或網路磁碟一致性。

知識替代交易另有 Vault pending 標記及私有 before/after 計畫；標記存在時普通知識操作拒絕。全部驗證後寫收據再移除精確工具標記，讀取前後收據防止剛好完成的交易造成混合輸出。合作鎖＋exact hash 保護兩份筆記與其餘目錄，未知人工變更拒絕覆蓋，不自動回滾、刪筆記或搶鎖。機器遷移未帶原私有計畫時，只能人工核對；不能靠刪標記宣稱修復。多 Vault 副本依原衝突政策重新比較，不略過授權。

## 多檔 checkpoint 與復原

以 journal 記錄舊 hash、新 snapshot_id 及預定檔案；準備 State/Handoff 與備份，替換 Markdown，最後公布 checkpoint.json。讀者必須檢查兩個 hash 及 snapshot_id，不把混合版本當成完整保存。

中斷後偵測 checkpoint 不一致，使用既有 journal 預覽及完成交易。復原前再次核對當前 hash。發現使用者後續修改就保留現況、原檔、暫存與提案供人工審查。備份清理需要明確操作。

目前 Windows 案例涵蓋程序終止、檔案佔用、唯讀目標及修復時變動的目標。既有私有目錄採唯讀的 `registry audit`，新私有目錄的寫入需通過權限核對。斷電與儲存裝置故障尚待測量。[T11 復原證據](../verification/ACCEPTANCE-TESTS.md#t11-中斷-checkpoint-的復原2026-12-01)

Repo 與 Vault 不建立跨磁碟交易。知識保存失敗獨立回報，不因其失敗而回滾程式碼或假稱完整保存。

## 敏感內容

不採集環境變數全文、憑證檔、完整對話或無限制工具輸出。檢查私鑰、已知 Token 模式、URL userinfo 等，命中時拒絕寫入並遮罩診斷，不重印秘密。公開 Manifest 不含本機路徑或私人帳號資料。

Registry／備份限制目前使用者，不放寬 ACL。備份舊內容前同樣考慮原檔可能已有敏感資料；不得把私密備份轉存公開位置。

Git 觀察前後會核對 HEAD、分支與 upstream 名稱。若期間變動，回報 GIT_CHANGED_DURING_OBSERVATION，checkpoint 暫停，recover 則保留可核對的記憶並降級。前後相同仍可能漏掉中途改動後還原。Git 工作樹指紋會在開啟檔案前檢查父目錄與檔案類型，略過連結、多重硬連結、reparse point 與特殊檔案。單檔上限 4 MiB，整次上限 16 MiB，另最多讀一個 byte 判定是否超限。 內容指紋最多處理 2,048 個變更路徑。Git index 查詢依 Windows 命令列長度分批，保留穩定排序。檔案不適合讀取時，Git 的變更清單仍可用，內容指紋標為未確認。此檢查不涵蓋非合作程序在檢查與開啟之間替換檔案。

秘密偵測不可能保證識別所有未知憑證。最小收集、欄位限制與差異審閱仍是主要控制。保存驗收證據時使用假憑證及合成資料。

## 主要風險表

| 風險 | 防範／限制 |
| --- | --- |
| Agent 未啟動恢復 | 明確入口、來源證據、真實新對話驗收 |
| Fork 複製 ID | 首次 checkout grant，不憑 ID 授權 |
| Vault 權限不足 | 唯讀降級，最小範圍配置 |
| 多副本分歧 | 顯式候選，不依 mtime 猜權威 |
| 中文／版本去重錯誤 | Unicode、條件檢查、近似只提案 |
| 過時摘要 | Git／實際檔案優先 |
| 自我參照 Commit | 保存前程式碼基準及清楚排除範圍 |
| 外部編輯競態 | expected hash、備份、衝突保留，限制保證 |
| 跨機同步競態 | 使用同步完成穩定副本，無分散式承諾 |
| Prompt injection | 資料與指令分離，工具不執行筆記 |
| 過度自動化 | 事件驅動、有界讀取、無常駐服務 |

## 知識修訂提案

單篇 propose 的 payload 與 JSON 在本機 Registry 同層保存，不向 Vault 發布。plan_hash 綁定提案，提案再綁定輸入、原檔、知識目錄與 Project／Vault context。apply 在合作鎖內重新檢查授權及所有 hash；目錄中即使是不相關筆記改變，也保守要求重新提案。原檔備份後單檔替換，不修改其他筆記或移除歷史。這不提供非合作程序或跨機同步的全面隔離。

精確去重會回傳既有 ID，不自動合併來源或新驗證日期；近似候選需要額外明確保留。只有完整的授權範圍掃描才可新增／修訂。verified 內容或環境變更要求新驗證時間與證據，或明確降級；資料驗證不是實際重跑技術步驟。

## 必要驗證

原生適配為獨立 --native 明確預覽／套用：只追加已審核的固定引用，保留既有原文。原文備份在本機 adapter-backups/，建立時受限並確認權限，且納入 audit；疑似憑證在備份前拒絕。依賴及完整原檔 hash 改變即拒絕，不以知識正文生成指令。既有檔案核對 file identity 後只追加，保留原有 ACL／mode，避免原子替換繼承較寬的父權限；短寫入／中斷保留原前綴及備份，不宣稱 crash-atomic 或非合作程序隔離。Agent 的原生規範仍是指令，記憶資料仍是不可信歷史資料；產生入口不賦予 Vault 存取權，也不等於已驗證自動載入。

2026-11-07 加入新 home 的受限建立：Windows 使用 [CreateDirectoryW 的 security attributes](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createdirectoryw)，搭配 [SDDL 轉換](https://learn.microsoft.com/en-us/windows/win32/api/sddl/nf-sddl-convertstringsecuritydescriptortosecuritydescriptorw) 與 protected DACL。先確認 persistent ACL，再建立並重新稽核，避免先建立一般目錄再收緊的空窗。Unix 以 0700 建立並重新檢查。只影響新目錄，不呼叫 ACL 修改 API；既有 home 的風險仍由稽核指出，不自動搬移或收緊。

2026-11-14 將相同的受限建立用於 journal、計畫與備份子目錄。現有子目錄及空白暫存檔先核對 ACL／mode，才寫入正文；有風險時保留既有資料供檢查。Unix 舊版 artifact 目錄若無群組／其他寫入權，且上層 home 已確認受限，可以沿用。此檢查與本機合作鎖共用，目錄擁有者仍應控制其上層路徑。

此保護不涵蓋惡意同使用者程序、管理員、共享父目錄擁有者的刪除／替換能力、檔案系統／同步工具後續改動，或跨機分散式隔離。建立中斷可能留下受限空目錄，不自動刪除；再次明確 init 會拒絕既有 home。

2026-10-29 已加入唯讀 registry audit，檢查指定本機 Registry 目錄／檔案與已知私有 artifacts；結果不是完整 effective-access 或 ACL 自動強化。Windows 依 [GetNamedSecurityInfoW](https://learn.microsoft.com/en-us/windows/win32/api/aclapi/nf-aclapi-getnamedsecurityinfow) 讀 owner／DACL，再逐項檢查 ACE，不呼叫外部權限腳本或改 privileges。null DACL 與空 DACL 分別回報風險與無存取待核對，依 [Microsoft 定義](https://learn.microsoft.com/en-us/windows/win32/secauthz/null-dacls-and-empty-dacls)。其他 allow grant 保守列為風險，未知 ACE／讀取失敗／超限列未確認；不以 allow/deny 的簡化判斷宣稱完整有效權限。SYSTEM／Administrators 視為 OS 特權主體，不能隔離它們或同使用者程序。

Windows ACL、junction/symlink、檔案佔用、鎖持有、並行寫入、半完成 checkpoint、手動修改後復原、惡意筆記與假 Token、未知 Schema。完整案例見 [驗收計畫](../verification/ACCEPTANCE-TESTS.md)。
