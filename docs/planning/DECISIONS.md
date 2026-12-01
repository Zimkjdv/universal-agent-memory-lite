# 決策狀態與批准邊界

本文件區分使用者明確需求與建議實作。2026-10-18 的文件 Commit／Push 不代表 Phase 5 授權；2026-10-22 使用者另行授權選取重要項目實作雛形及完成後 Commit／Push。該授權仍不表示完整 MVP 或所有選配設計已批准。

## D01–D13 規格審核（2026-12-01）

本表記錄目前雛形採用的契約、驗收證據及待辦。使用者授權完成未結的 ROADMAP 驗收、逐項提交推送，並暫緩 Claude Code。發布與新選配仍依各自的需求和核准範圍。

| ID | 核對後的狀態 | 規格與證據 |
| --- | --- | --- |
| D01 | 採用 Python 3.11+、Git、PyYAML。建置依賴和執行依賴各自記錄。 | [安裝指南](../guides/INSTALL.md)、[T13 離線驗收](../verification/ACCEPTANCE-TESTS.md#t13-最小依賴及手動-markdown-降級2026-12-01) |
| D02 | 採用 YAML Manifest／frontmatter 與 JSON Registry／checkpoint。Schema v1 和有限解析有明確錯誤狀態。 | [資料格式](../design/DATA-SCHEMAS.md)、[T14 降級驗收](../verification/ACCEPTANCE-TESTS.md#t14-壞格式與缺檔降級2026-12-01) |
| D03 | 採用 Repository 作為 State／Handoff 的權威，Vault 保存反向索引與共用知識。 | [架構](../design/ARCHITECTURE.md)、[資料格式](../design/DATA-SCHEMAS.md) |
| D04 | 採用 `.uaml/vault.yaml` 與受限的 `UAML/` 子樹，Registry 授權核對身份原文。 | [Binding Resolver](../design/BINDING-RESOLVER.md)、[威脅模型](../design/SECURITY-AND-RISKS.md) |
| D05 | 採用 UUID 保存 Project／Vault／Memory 身份。搬遷保留 ID，顯式 Fork 產生新專案身份。 | [資料格式](../design/DATA-SCHEMAS.md)、[T06 搬遷驗收](../verification/ACCEPTANCE-TESTS.md#t06-vault-搬遷2026-12-01) |
| D06 | 採用逐 checkout 授權與明確撤銷。Remote、身份或綁定證據改變後重新審查。實際 GitHub Fork 證據由 T16 追蹤。 | [Binding Resolver](../design/BINDING-RESOLVER.md)、[正式驗收](../verification/ACCEPTANCE-TESTS.md) |
| D07 | 採用合作鎖、expected hash、受限備份及 checkpoint。可完成既有 journal，衝突保存人工編輯。 | [威脅模型](../design/SECURITY-AND-RISKS.md)、[T11 終止程序](../verification/ACCEPTANCE-TESTS.md#t11-中斷-checkpoint-的復原2026-12-01) |
| D08 | 採用精確重複還原既有 ID、近似內容先審核，以及適用條件差異保留。語意去重屬首版後的選配方向。 | [架構](../design/ARCHITECTURE.md)、[T09 去重驗收](../verification/ACCEPTANCE-TESTS.md#t09-中英文與並行去重2026-12-01) |
| D09 | 採用手動 Markdown 入口及選配的受審核原生短引用。Hooks 和 Skills 保持延後。桌面／原生 shell 由 T01 追蹤，Claude Code 由 T02 暫緩。 | [接管指南](../guides/AGENT-GUIDE.md)、[正式驗收](../verification/ACCEPTANCE-TESTS.md) |
| D10 | 採用本機合作程序與檔案系統的保證範圍。既有私有目錄唯讀稽核，新目錄受限建立。斷電、惡意同使用者程序與跨機同步仍屬風險邊界。 | [威脅模型](../design/SECURITY-AND-RISKS.md)、[T12 安全驗收](../verification/ACCEPTANCE-TESTS.md#t12-安全與非侵入2026-12-01) |
| D11 | 採用有環境與證據的 verified 狀態。修訂步驟／條件需新驗證或降級，替代採雙向關聯且保留歷史。 | [資料格式](../design/DATA-SCHEMAS.md)、[架構](../design/ARCHITECTURE.md) |
| D12 | 採用預設 32 KiB 恢復摘要、預設五筆搜尋候選摘錄及顯式截斷。Codex CLI 的一般對話、精簡恢復與搜尋已有量測。 | [安裝指南](../guides/INSTALL.md)、[T15 量測](../verification/ACCEPTANCE-TESTS.md#t15-普通對話精簡恢復與搜尋) |
| D13 | 以目前可取得的使用者要求、歷史提交與實測證據為依據，未取得的對話保留未知。 | [產品需求](PRODUCT-REQUIREMENTS.md)、[歷史歸檔](../../CHANGELOG.md) |

規格、Schema、威脅模型及合成 fixtures 的交付對照如上。首版仍須檢查 [正式驗收](../verification/ACCEPTANCE-TESTS.md) 及 [發布閘門](../verification/RELEASE-CHECKLIST.md) 的剩餘條件。

## 本輪採用（2026-10-22）

在建立雛形的授權內，採用 D01–D07 的必要子集及 D10 的保證邊界：Python/PyYAML、YAML/JSON、Repo 權威、UUID、獨立 Vault 子樹、checkout 反向索引讀取授權、合作鎖／hash／備份／checkpoint。未完成完整 M0、ACL 強化、repair、一般 Vault 寫入或全套提案介面，不把初步採用改標為全部驗收完成。

目前僅支援標準三個 docs/memory 路徑，防止 Manifest 導向覆寫其他專案檔。D08 知識去重、D09 自動適配、D11 知識生命週期與 D12 完整效能預算仍待實作／確認；恢復正文目前每篇最多 12 KiB，明示截斷，不宣稱整份 JSON 一定低於 32 KiB。

### 優先項目進展

使用者已明確要求繼續三項優先工作並逐項 Commit／Push。第一項已加入 checkpoint repair；第二項採用 Knowledge 的嚴格 Schema 與單層有界文字搜尋，不新增索引依賴。知識存取預設 none，由 trust --knowledge 明確設定 read/write；write 仍只限 Knowledge 子樹。這不代表 Agent 自動適配或完整 MVP 已完成。

第三項已採用 D08 的精確去重與近似只提案，以及單篇 propose/apply、原檔／payload／目錄 hash 與備份。D11 已實作資料層驗證與修訂 freshness 檢查，不宣稱驗證技術解法本身。D09 Agent 自動適配、D12 全面效能驗收及跨筆記 supersession 仍待後續；32 KiB 全報告預算尚未完成。

第三輪先實作 D12 的有界恢復投影：--compact 預設 32 KiB、可調 8–64 KiB，計入實際 UTF-8 CLI 輸出。這是可驗證的輸出限制；不宣稱已完成大型資料 I/O／耗時與真實 Agent Token 效能驗收。完整 recover 保持原契約。

D09 的必要子集採獨立手動 Markdown 入口與共用工作流程；預覽／套用不改既有 AGENTS.md／CLAUDE.md，不繼承授權。原生引用只提供人工選配說明，不自動啟用，不依賴特定 Agent 版本；真實雙向對話仍需驗收。

D11 跨筆記替代採兩份既有筆記的明確 supersede 計畫；保留正文與驗證、不推論環境相容。替代可為 experimental，審查時明示未驗證，不提升信心。pending 標記阻擋未完成狀態，完整後收據支援讀取一致性檢查；只提供本機合作程序保證。這完成雙篇替代子項，不代表所有跨機／非合作編輯或完整生命週期實機驗收。

## 已確認的產品邊界

第四輪（2026-10-29）先採唯讀私有資料權限稽核，避免在未審查的共用 Registry 目錄自動改 ACL。工具只判斷限定範圍的保守授權風險；未知 ACE／extended ACL／超限不宣稱安全。新資料預設保護與既有資料 ACL 安全化仍為後續工作，沒有因稽核子項完成而改標為全面完成。

跨機來源預檢採兩種模式；GitHub 模式要求四檔等於 HEAD，並提供獨立、可審查的 -text 規則保護原始 hash，不改既有 root 規則或 Git 全域設定。等效自訂規則不自動認證，以人工驗證保留既有意圖。預檢只使用本機 tracking evidence，不宣稱知道遠端即時狀態；新機必須重新註冊與核准。

第二輪依使用者優先工作授權，加入唯讀 validate、明確目標的獨立 Fork，以及已註冊副本的有界比較。副本分歧以本機 hash 綁定權威選擇解決，不以最新 mtime 猜測，不合併或同步內容。一般恢復只讀身份與本專案索引；已授權 Knowledge 的副本比較限明確操作。這些是雛形採用的保守策略，仍須正式實機驗收。

- 正式名稱 Universal Agent Memory Lite（UAML），首版目標 v0.1.0，無舊版相容要求。
- Local-first、Markdown-first、portable、agent-agnostic、non-invasive。
- Repository–Vault Portable Binding 為核心功能，不可省略。
- Windows 11、Codex、Claude、Git/GitHub、Obsidian／Markdown 為首批目標。
- 不將未保存內容當成可恢復；不把歷史記憶當最新事實。
- 基本能力不得強制依賴 MCP、QMD、向量 DB、模型或背景服務。
- 保留既有規範；不未經批准修改其他 Agent 全域設定。
- 16 項驗收不得以降低要求或隱藏錯誤取得通過。
- Phase 5 須在 Phase 1–4 審核後取得明確授權。

## 原建議與後續決策索引

| ID | 選擇 | 建議與理由 |
| --- | --- | --- |
| D01 | 核心語言／依賴 | Python 3.11+、Git、PyYAML；低依賴跨平台檔案工具 |
| D02 | 控制格式 | YAML Manifest/frontmatter；JSON Registry/checkpoint；嚴格限制解析 |
| D03 | 專案狀態權威 | v0.1 固定 Repository，Vault 不複製進度 |
| D04 | Vault 佈局 | .uaml/vault.yaml＋獨立 UAML/ 子樹，避免干擾既有筆記 |
| D05 | 穩定身份 | 隨機 UUID；名稱／Remote 只作提示 |
| D06 | Fork 與信任 | 每個新 checkout 一次核准，重要 Binding 變更重新確認 |
| D07 | 安全更新 | 提案／明確操作＋expected hash＋合作鎖＋備份＋checkpoint |
| D08 | 去重 | 精確重複阻止新增；近似只提案；條件差異保留 |
| D09 | 適配 | 手動恢復必備；專案短引用／Skills 選配；Hooks 延後 |
| D10 | 保證範圍 | 本機檔案系統合作程序；不承諾跨機同步／非合作編輯完全一致 |
| D11 | 驗證生命週期 | verified 需證據與環境；修改步驟／條件後重新驗證 |
| D12 | 效能預設 | 32 KiB 摘要、五篇完整候選、普通對話零自動 Vault 掃描 |
| D13 | 歷史材料限制 | 以使用者完整規格定稿，未取得的歷史助理回答不作依據 |

既有專案已包含 MIT LICENSE；本次保留。若重用上游程式碼，仍須逐項處理通知，不因專案同為 MIT 就省略來源要求。

## 需要實機而非討論決定的事項

- Windows Codex 桌面版入口是否可靠載入，外部 Vault 權限如何授予。
- 實際 Claude 版本與 CLAUDE.md／AGENTS.md 載入規則。
- 真實雙向交接、第二台乾淨 Windows 恢復。
- 檔案佔用、ACL、junction、中文路徑及暫存替換。
- 搜尋與摘要預算的實際表現。

## 未來決策記錄方式

批准後記錄決策 ID、日期、批准範圍、取捨與影響文件；不把「已寫進文件」改標為「已批准」。重大變更回到需求及驗收追溯，避免只改一份摘要造成矛盾。
