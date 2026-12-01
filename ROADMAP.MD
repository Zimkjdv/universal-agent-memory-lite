# UAML Roadmap

目前可安裝版本為 `0.1.0.dev0`，首版目標為 `v0.1.0`。2026-12-01 對照 GitHub main `c75db5e`、CLI 與驗收記錄更新。2026-10-22 的授權涵蓋部分 Phase 5 雛形；完整 MVP 及發布仍待核准。歷次交付、測試數與提交見 [CHANGELOG](CHANGELOG.md)。

## 建議優先順序

先修正會讓使用者誤判操作結果的 CLI 問題，再收集首版欠缺的實機證據。以下是待做工作；已重現的問題與建議的驗收條件分列於各項之下。首版的使用者介面是命令列和 Markdown 接管文件。[產品需求](docs/PRODUCT-REQUIREMENTS.md)

- [ ] **P1　修正 Vault 註冊與搬遷成功後的文字輸出。** 在臨時 Vault 實測，兩個命令均在 Registry 更新後以 `KeyError: 'id'`、exit 1 結束。`registry.register` 回傳的副本含 `candidate_id`、`path`；`cli.render` 把同名的 `candidates` 當成含 `id`、`score` 的相似筆記。現有可用路徑是把全域 `--json` 放在子命令之前。[Registry 回傳資料](src/uaml/registry.py) · [CLI 輸出](src/uaml/cli.py)
  - [ ] 驗收：從 CLI 以文字和 JSON 各做首次註冊、加入第二副本及搬遷；成功時 exit 0，候選路徑與選定狀態符合磁碟上的 Registry，相似筆記仍顯示 ID 與分數。錯誤 Vault ID 應維持既有 Registry 並回報診斷。

- [ ] **P1　完成真實 Agent 接管與第二個 Windows 環境的恢復。** 先排 T02、T03、T08、T15。T01 只有 Windows 10 Codex CLI 搭配受限 fixture 工具的對話證據；原生 shell 曾受 sandbox 阻擋，桌面端、Claude 與 Windows 11 尚待驗證。[驗收實錄](docs/ACCEPTANCE-TESTS.md) · [接管指南](docs/AGENT-GUIDE.md)
  - [ ] 驗收：按下方對應的 T 編號保存環境版本、操作紀錄、來源 hash 與結果。缺少第二環境、Agent 或權限時，標出受阻步驟及受影響的情境。

- [ ] **P2　讓「預覽」與「套用」的參數具有一致行為。** `repair --expect-plan` 和 `project fork --proposal … --expect-plan …` 在沒有 `--apply` 時會進入預覽並忽略 hash；`migration rules`、`adapter` 已將同一組合列為用法錯誤。使用者目前無法從成功的預覽得知 hash 是否真的核對過。[命令分派](src/uaml/cli.py) · [repair](src/uaml/repair.py)
  - [ ] 驗收：上述兩條路徑遇到多餘 hash 均回報 `COMMAND_INVALID`、退出碼非零且不寫入。各自驗證正常預覽、有效 hash 套用、過期 hash 拒絕和既有計畫續做。

- [ ] **P2　讓人能從 CLI 說明找到下一個命令。** 實測頂層 `--help` 列出 12 個命令或群組，只有 4 個附用途摘要。`knowledge add` 成功時 JSON 有筆記 ID，文字介面未顯示它，使用者要再查詢才能執行 `knowledge get`。[CLI](src/uaml/cli.py) · [Knowledge 回傳欄位](src/uaml/knowledge.py)
  - [ ] 驗收：頂層 help 為 12 個現有入口提供用途，並在範例示範全域選項位置。以臨時筆記執行純文字新增，直接複製顯示的 ID 即可查回同篇；同一流程的 JSON 欄位及退出碼維持相容。

- [ ] **P2　讓恢復與驗證共用 Markdown 章節辨識。** `context.split_sections` 與 `validation.sections` 各自辨識二級標題及 code fence。未來若只改其中一處，可能出現驗證接受某個章節、精簡接管卻找不到它的情況。適合共用的是標題與 fence 的辨識；優先順序、截斷與必填章節規則各有不同用途。[精簡恢復](src/uaml/context.py) · [章節驗證](src/uaml/validation.py)
  - [ ] 驗收：以同一組中文標題、空／重複章節、反引號與波浪號 fence、區塊內假標題驗證兩條入口辨識相同的章節邊界。保留 validate 的缺漏診斷與 compact 的優先順序及 UTF-8 輸出上限。

- [ ] **P2　對齊新手指南、已實作命令與接管證據。** README 的命令總覽未列 `project untrust`，安裝指南已有完整撤權步驟。README 對真實接管只寫「仍待完成」，使用者難以分辨已有證據的 Codex CLI 路徑與仍待測的雙向交接。[README](README.md) · [安裝指南](INSTALL.md) · [實機驗收](docs/ACCEPTANCE-TESTS.md)
  - [ ] 驗收：讀者可由首頁走完「安裝 → 初始化 → 授權 → 保存 → 恢復 → 撤權」，理解 `trust --knowledge none` 與 `untrust` 各自保留哪些存取權。每個指令範例用實際 parser 核對，接管狀態連到對應平台與驗收記錄。

## Phase 1–7 與 M0–M8 出口

Phase 1 尚待實機假設驗證，Phase 2–4 待審核需求、架構與實作計畫。Phase 5 目前有可用雛形，Phase 6 要核對正式驗收，Phase 7 要完成文件與發布。下列里程碑保留原出口；審核可引用既有測試及歷史交付，只需補缺口。[實作計畫](docs/IMPLEMENTATION-PLAN.md) · [決策清單](docs/DECISIONS.md)

- [ ] **M0　固定規格、Schema、威脅模型與 fixtures。**
  - [ ] 驗收：逐項審核 D01–D13，記錄採用、延後或需實測的選擇、批准範圍與受影響的規格。
- [ ] **M1　安全路徑、Git 觀察與 Schema。**
  - [ ] 驗收：整理中文／長路徑、worktree、無 HEAD、損壞格式與不安全路徑案例，核對目標 Windows 環境的結果與降級診斷。
- [ ] **M2　Registry、可攜 Binding 與 checkout grant。**
  - [ ] 驗收：在目標環境核對搬遷、多候選、錯 ID、撤權與 Fork 拒讀，包含前述註冊／搬遷的 CLI 回歸。
- [ ] **M3　並行寫入、checkpoint 與安全復原。**
  - [ ] 驗收：核對並行、中斷、替換失敗及續做的目標內容與備份；保留人工編輯。記錄既有私有目錄的 ACL 處理決策與尚未量測的斷電／裝置故障邊界。現有證據涵蓋程序終止與新建私有資料的權限。
- [ ] **M4　State、Handoff 與 Git 實況核對。**
  - [ ] 驗收：對照原始 State／Handoff、checkpoint 與 Git，確認任務、阻礙、下一步、過時或缺失的來源能在接管輸出辨識。
- [ ] **M5　跨專案知識、文字搜尋與去重。**
  - [ ] 驗收：核對中文、版本及否定條件、索引失效／目錄不完整時的結果；由另一個已授權 Agent 實際查回知識並核對適用環境。
- [ ] **M6　Codex 與 Claude 適配。**
  - [ ] 驗收：在真實新對話完成雙向交接，確認既有 Agent 規範生效，記錄手動入口、原生入口及必要權限。
- [ ] **M7　Windows 11 與跨機強化。**
  - [ ] 驗收：完成下方 T01–T16 正式證據核對，對尚未執行、失敗及平台限定結果保留說明。
- [ ] **M8　文件、安裝與發布準備。**
  - [ ] 驗收：完成下列發布閘門，能以核准提交重建、離線安裝並驗證確切的發行檔案。

## 正式驗收待辦

每一格追蹤首版仍需補齊或核對的證據。已完成的子情境以日期保留在 CHANGELOG；原始前置條件、操作與必備證據以[正式驗收表](docs/ACCEPTANCE-TESTS.md)為準。

- [ ] **T01 新對話恢復**　核對 Windows 11／桌面及原生 shell 的正常接管路徑，留存來源 hash 與前後兩段對話。2026-11-14 的 CLI fixture 對話已歸檔。
- [ ] **T02 雙向交接**　取得 Codex → Claude Code → Codex 三份快照，分別核對 Git、上一步成果與下一步。
- [ ] **T03 GitHub 加 Vault 跨機**　在第二個乾淨 Windows 環境從已推送的提交 Clone，重新註冊、核准及恢復，比對四檔 bytes、IDs 與快照。
- [ ] **T04 本地 Repo 恢復**　核對有未推送提交及 staged／unstaged／untracked 的本地複本；恢復後分類與 hash 一致，遠端新鮮度明示未知。
- [ ] **T05 自動 Binding**　在已核准 checkout 的不同子目錄重複解析，核對相同 IDs、無重複詢問路徑與唯讀前後快照。
- [ ] **T06 Vault 搬遷**　移動已註冊的 Vault 後從 CLI 重新定位並恢復，核對 Registry 的新位置與未變的可攜 IDs。
- [ ] **T07 Vault 異常**　核對不存在、錯 ID、多候選、記憶缺失、ACL 拒絕、分歧副本六種診斷與前後快照。
- [ ] **T08 跨專案知識**　B 專案的另一個真實 Agent 找回 A 的 verified 筆記，留存同一 ID、環境／版本及來源證據。
- [ ] **T09 去重**　對照中英文、近似、並行及不同條件的 ID、數量與差異，確認需審核的候選與精確重複各得預期結果。
- [ ] **T10 過時記憶**　核對舊提交、已分岔分支、環境版本差異及單純記憶提交，記錄 Agent 採用的現況證據。
- [ ] **T11 中斷恢復**　將 2026-11-14 Windows 10 的五個程序終止點、備份與原快照修復結果對照正式要求；標示斷電／裝置故障的證據邊界。
- [ ] **T12 安全與非侵入**　核對既有規範、合成秘密、不可信筆記、越界連結、ACL 及並行變更前後的內容與權限。
- [ ] **T13 最小依賴**　在乾淨環境演練基本 CLI、Git 與人工 Markdown 降級，記錄所需依賴及結果。
- [ ] **T14 降級**　核對壞 YAML／索引、部分缺檔與未知 Schema 時 resolve／recover／validate 的可讀來源、診斷及唯讀結果。
- [ ] **T15 效率與干擾**　補真實 Agent 普通對話、一次恢復及搜尋的 I/O、耗時、載入量與 token。2026-11-14 合成資料的 CLI 量測已歸檔。
- [ ] **T16 改名與 Fork**　以實際改名、Remote 變更及 GitHub Fork 核對搬遷保留 ID、未核准時零私人內容讀取、獨立 Fork 取得新 ID。

## 發布閘門

- [ ] **審核完整 MVP 與首版文件。**
  - [ ] 驗收：確認重大決策與授權範圍。逐項核對安裝、Codex／Claude、Binding、遷移、交接、安全及故障排除指南；所有失敗、未知、平台跳過與適用限制均可追溯。
- [ ] **核對確切的發布提交並取得發布授權。**
  - [ ] 驗收：核對版本、授權與公開內容，取得目標提交的 Windows／Linux CI、wheel／sdist SHA-256 及獨立離線安裝結果，依[發布檢查表](docs/RELEASE-CHECKLIST.md)完成核准。

**首版以後的可選方向**包括 MCP、QMD、語意搜尋、Hooks、自訂 Obsidian UI、其他 Agent 與其他作業系統，均待另行評估。首版維持本機合作程序、Markdown 與事件驅動的範圍，排除分散式鎖、CRDT、背景整理與全聊天封存。
