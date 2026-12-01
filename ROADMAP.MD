# UAML Roadmap

目前可安裝版本為 `0.1.0.dev0`，首版目標為 `v0.1.0`。2026-12-01 對照 GitHub main `c75db5e`、CLI 與驗收記錄更新。2026-10-22 的授權涵蓋部分 Phase 5 雛形；完整 MVP 及發布仍待核准。歷次交付、測試數與提交見 [CHANGELOG](CHANGELOG.md)。

## Phase 1–7 與 M0–M8 出口

Phase 1 尚待實機假設驗證，Phase 2–4 待審核需求、架構與實作計畫。Phase 5 目前有可用雛形，Phase 6 要核對正式驗收，Phase 7 要完成文件與發布。下列里程碑保留原出口；審核可引用既有測試及歷史交付，只需補缺口。[實作計畫](docs/IMPLEMENTATION-PLAN.md) · [決策清單](docs/DECISIONS.md)

- [ ] **M6　Codex 與 Claude 適配。**
  - [ ] 驗收：在真實新對話完成雙向交接，確認既有 Agent 規範生效，記錄手動入口、原生入口及必要權限。
- [ ] **M7　Windows 11 與跨機強化。**
  - [ ] 驗收：完成下方 T01–T16 正式證據核對，對尚未執行、失敗及平台限定結果保留說明。
- [ ] **M8　文件、安裝與發布準備。**
  - [ ] 驗收：完成下列發布閘門，能以核准提交重建、離線安裝並驗證確切的發行檔案。

## 正式驗收待辦

每一格追蹤首版仍需補齊或核對的證據。已完成的子情境以日期保留在 CHANGELOG；原始前置條件、操作與必備證據以[正式驗收表](docs/ACCEPTANCE-TESTS.md)為準。

- [ ] **T01 新對話恢復**　核對 Windows 11／桌面及原生 shell 的正常接管路徑，留存來源 hash 與前後兩段對話。2026-11-14 的 CLI fixture 對話已歸檔。
- [ ] **T02 雙向交接（暫緩）**　取得 Codex → Claude Code → Codex 三份快照，分別核對 Git、上一步成果與下一步。
- [ ] **T16 改名與 Fork**　本機改名、Remote 變更、來源 Vault 拒讀及獨立 Fork 的新 ID 已驗證。仍需在可用的另一個 GitHub 帳號或組織 Fork 合成驗收分支，核對 Clone 繼承原 Manifest 後的相同行為。[本機證據](docs/ACCEPTANCE-TESTS.md#t16-本機改名及-fork-準備2026-12-01)

## 發布閘門

- [ ] **審核完整 MVP 與首版文件。**
  - [ ] 驗收：確認重大決策與授權範圍。逐項核對安裝、Codex／Claude、Binding、遷移、交接、安全及故障排除指南；所有失敗、未知、平台跳過與適用限制均可追溯。
- [ ] **核對確切的發布提交並取得發布授權。**
  - [ ] 驗收：核對版本、授權與公開內容，取得目標提交的 Windows／Linux CI、wheel／sdist SHA-256 及獨立離線安裝結果，依[發布檢查表](docs/RELEASE-CHECKLIST.md)完成核准。

**首版以後的可選方向**包括 MCP、QMD、語意搜尋、Hooks、自訂 Obsidian UI、其他 Agent 與其他作業系統，均待另行評估。首版維持本機合作程序、Markdown 與事件驅動的範圍，排除分散式鎖、CRDT、背景整理與全聊天封存。
