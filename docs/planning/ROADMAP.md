# UAML Roadmap

目前可安裝版本為 `0.1.0.dev0`，首版目標為 `v0.1.0`。2026-12-01 對照 GitHub main `c75db5e`、CLI 與驗收記錄更新。2026-10-22 的授權涵蓋部分 Phase 5 雛形；完整 MVP 及發布仍待核准。歷次交付、測試數與提交見 [CHANGELOG](../../CHANGELOG.md)。

## Phase 1–7 與 M0–M8 出口

M0–M5 已完成規格審核及核心驗收，M7 已核對 Windows 11、跨機及 16 個正式驗收情境。尚缺的情境和發布前置條件列於下方。[實作計畫](IMPLEMENTATION-PLAN.md) · [決策清單](DECISIONS.md)

- [ ] **M6　Codex 與 Claude 適配（雙向交接暫緩）。**
  - [ ] 驗收：在真實新對話完成雙向交接，確認既有 Agent 規範生效，記錄手動入口、原生入口及必要權限。
- [ ] **M8　文件、安裝與發布準備。**
  - [ ] 驗收：完成下列發布閘門，能以核准提交重建、離線安裝並驗證確切的發行檔案。
  - 開發版 `aeb95f3` 四組 CI 已通過離線安裝及完整測試，保留 wheel／sdist 雜湊。[開發版封裝預檢](../verification/RELEASE-CHECKLIST.md#開發版封裝預檢2026-12-02)

## 功能接近完成後的整理方向

- **文件拆分**：依 README 的任務導覽檢視內容。例如，安裝指南可拆成首次試用與 CLI 命令參考，驗收文件可拆成驗收條件與歷次執行證據。若調整路徑，一併核對交叉連結、章節錨點與 sdist 收錄清單。
- **程式模組化**：從 CLI 與 Web UI 對同一操作的呼叫流程檢視職責。若發現重複的業務邏輯，再評估抽到對應功能模組，並以現有 CLI、Web 與功能測試核對行為。

## 正式驗收待辦

每一格追蹤首版仍需補齊或核對的證據。已完成的子情境以日期保留在 CHANGELOG；原始前置條件、操作與必備證據以[正式驗收表](../verification/ACCEPTANCE-TESTS.md)為準。

- [ ] **T01 新對話恢復**　待已登入 Codex 的 Windows 11 桌面及原生 shell，重驗正常接管並留存來源 hash 與兩段對話。Windows 10 CLI fixture 已有證據，最新的原生 PowerShell 探測仍受讀取限制。[驗收紀錄](../verification/ACCEPTANCE-TESTS.md#t01-真實-codex-cli-新對話2026-11-14)
- [ ] **T02 雙向交接（暫緩）**　取得 Codex → Claude Code → Codex 三份快照，分別核對 Git、上一步成果與下一步。
- [ ] **T16 改名與 Fork**　本機改名、Remote 變更、來源 Vault 拒讀及獨立 Fork 的新 ID 已驗證。仍需在可用的另一個 GitHub 帳號或組織 Fork 合成驗收分支，核對 Clone 繼承原 Manifest 後的相同行為。[本機證據](../verification/ACCEPTANCE-TESTS.md#t16-本機改名及-fork-準備2026-12-01)

## 發布閘門

- [ ] **核對確切的發布提交並取得發布授權。**
  - [ ] 驗收：核對版本、授權與公開內容，取得目標提交的 Windows／Linux CI、wheel／sdist SHA-256 及獨立離線安裝結果，依[發布檢查表](../verification/RELEASE-CHECKLIST.md)完成核准。
  - 正式提交與版本需在 T01、T02、T16 符合首版條件後核准。

**首版以後的可選方向**包括 MCP、QMD、語意搜尋、Hooks、自訂 Obsidian UI、其他 Agent 與其他作業系統，均待另行評估。首版維持本機合作程序、Markdown 與事件驅動的範圍，排除分散式鎖、CRDT、背景整理與全聊天封存。
