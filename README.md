# Universal Agent Memory Lite (UAML)

**Local-first, Markdown-first, portable memory and handoff for AI coding agents.**

UAML 以可攜式 Repository–Vault Binding，連結 Git 專案、專案交接記錄與本地 Obsidian 知識庫，讓 Codex、Claude Code 及未來其他 Agent 接續已持久化的開發工作。

> **目前狀態：可本地安裝的 `0.1.0.dev0` 開發版，提供 CLI 與選用的 Web UI。完整 MVP 尚未完成。**
> 2026-10-22 已獲授權先實作 Roadmap 的部分核心項目。具備身份初始化、Registry、checkout 授權、保存／恢復與中斷補完，以及明確授權的共用知識儲存／搜尋、去重、安全修訂與雙向替代關聯。已有 Agent 獨立手動入口、選配原生短引用及新私有目錄保護。GitHub Clone 已在獨立 Windows 11 虛擬機驗證，真實 Agent 雙向接管暫緩。`v0.1.0` 是目標首版。

## 目標情境

- 新對話找回專案狀態、未完成工作、Blockers 與下一步。
- Codex → Claude Code → Codex 雙向交接。
- 取得已 Push 的 Repository 與正確 Vault 後，在另一台電腦重新定位及恢復。
- 使用本地 Repository 與 Vault 接續未提交的工作，避免覆蓋使用者成果。
- 跨專案查詢有來源、適用環境與驗證證據的技術知識。
- 異常中斷後使用最後保存資料與 Git 重建必要上下文，明確標示缺失。

UAML 不宣稱恢復未保存的對話、推理、檔案或完整執行環境。

## 建議架構

| 層 | 保存內容 | 權威來源 |
| --- | --- | --- |
| Git Repository | Portable Binding、Project State、Handoff、決策 | 專案開發狀態 |
| Obsidian / Markdown Vault | Vault ID、反向專案索引、技術知識 | 跨專案知識 |
| 本機 Registry | Vault 本機路徑、候選副本、checkout 授權 | 本機定位與允許範圍 |

穩定 ID 不隨資料夾或 Vault 改名而改變。公開 Manifest 不放絕對路徑、憑證或私人設定。ID 只用於識別，**不代表讀取私人 Vault 的授權**。

專案進度以 Repository 為權威；Vault 不維護另一份獨立的「目前進度」。搜尋索引可以重建，不是權威資料。

## 初版原則

- Windows 11 優先，格式與核心介面保留跨平台能力。
- 不綁定模型或 AI 供應商。
- 基本功能不強制依賴 MCP、QMD、向量資料庫、本地模型或背景服務。
- Git、實際檔案與當前驗證優先於歷史摘要。
- 不自動執行筆記指令，不自動合併有實質差異的知識。
- 不擅改既有 `AGENTS.md`、`CLAUDE.md`、需求與安全規範。
- 事件驅動更新，不在每則訊息掃描或重寫 Vault。

Local-first 指 UAML 的儲存、解析與搜尋在本機進行；雲端 Agent 閱讀內容仍受該供應商的資料處理機制影響。

## 專案檔案架構

以下列出 UAML 原始碼庫的主要路徑。`project init` 在使用者專案建立的 `.uaml/project.yaml` 與 `docs/memory/`，以及 Vault 內的資料配置，另見[使用者資料結構](docs/design/ARCHITECTURE.md#建議使用者資料結構)。

```text
.
├── README.md                    專案概覽與文件入口
├── CHANGELOG.md                 已完成的變更
├── AGENTS.md                    Agent 在此專案的工作規則
├── REQUIREMENTS.md              需求有歧義時使用的釐清程序
├── AGENTS-MAINTENANCE.md        工作規則的維護方式
├── docs/                        專案文件
│   ├── guides/                  安裝、Web UI、Agent 接管與遷移指南
│   ├── design/                  架構、資料格式、綁定、安全與研究
│   ├── planning/                Roadmap、產品需求、決策與實作計畫
│   └── verification/            正式驗收紀錄與發布檢查
├── src/uaml/                    Python 套件（下列為主要入口）
│   ├── cli.py                   uaml 命令入口
│   ├── __main__.py              python -m uaml 入口
│   ├── web.py                   本機 Web 服務
│   ├── web_actions.py           Web UI 操作處理
│   └── web_assets/              瀏覽器介面 HTML、CSS 與 JavaScript
├── tests/                       依功能分檔的 unittest 測試
├── examples/                    可執行的 demo.py 與知識筆記範本
├── prompts/                     程式碼審查與清理用提示詞
├── scripts/                     啟動與發布工具
│   ├── verify_distribution.py   驗證發行檔內容與離線安裝
│   ├── web_ui.py                 Windows Web UI 背景服務管理
│   └── windows/                  start.bat 與 stop.bat
├── .github/workflows/ci.yml     持續整合流程
├── pyproject.toml               套件資訊、依賴與 CLI 入口設定
├── MANIFEST.in                  原始碼發行檔（sdist）收錄規則
└── LICENSE                      MIT 授權
```

在 `src/uaml/` 追蹤功能時，專案與 Vault 綁定可從 `binding.py`、`registry.py` 讀起；記憶保存與恢復看 `project_memory.py`、`recovery.py`；共用知識的搜尋、去重與修訂看 `knowledge.py`、`dedup.py`、`proposals.py`。

## 文件導覽

| 想做什麼 | 從哪裡開始 |
| --- | --- |
| 安裝並試用 | 依[安裝指南](docs/guides/INSTALL.md)跑第一次示範，或依 [Web UI 指南](docs/guides/WEB-UI.md)從瀏覽器操作。 |
| 交接工作或換電腦 | 新對話接手看 [Codex／Claude 接管指南](docs/guides/AGENT-GUIDE.md)；換機、Clone 或複製本地資料夾看[遷移指南](docs/guides/MIGRATION-GUIDE.md)。 |
| 確認產品範圍與進度 | [產品需求](docs/planning/PRODUCT-REQUIREMENTS.md)定義功能與驗收目標，[Roadmap](docs/planning/ROADMAP.md)追蹤剩餘工作，[Changelog](CHANGELOG.md)記錄已完成的變更。 |
| 理解設計與資料 | 從[架構](docs/design/ARCHITECTURE.md)掌握 Repository、Vault 與 Registry 的分工，再查[資料格式](docs/design/DATA-SCHEMAS.md)、[綁定解析流程](docs/design/BINDING-RESOLVER.md)或[安全與風險](docs/design/SECURITY-AND-RISKS.md)。 |
| 追溯設計或參與開發 | [研究報告](docs/design/RESEARCH.md)整理上游能力，[決策紀錄](docs/planning/DECISIONS.md)區分已確認與待定事項，[實作計畫](docs/planning/IMPLEMENTATION-PLAN.md)列出開發順序與測試策略。 |
| 驗收或準備發布 | [驗收計畫與紀錄](docs/verification/ACCEPTANCE-TESTS.md)列出 16 項情境及證據；[發布檢查表](docs/verification/RELEASE-CHECKLIST.md)涵蓋建置、CI 與離線安裝。 |
| 以 Agent 維護此專案 | 從[專案工作規則](AGENTS.md)開始；遇到需求歧義時使用[需求釐清程序](REQUIREMENTS.md)，調整長期規則時參考[規則維護指南](AGENTS-MAINTENANCE.md)。 |

## 安裝與使用狀態

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe examples/demo.py
```

示範使用臨時 Repository、Vault 與 Registry。要在自己的測試專案試用，可依序執行下列步驟。

1. 在 Windows 安裝 Python 3.11 以上與 Git，將 UAML 安裝到專案的虛擬環境。[Windows 安裝](docs/guides/INSTALL.md#windows-本地安裝)
2. 用 `vault init`、`vault register`、`project init` 建立綁定，審閱 Manifest 和 Vault 反向索引後，用 `project trust` 核准目前 checkout。[初始化與授權](docs/guides/INSTALL.md#手動試用流程)
3. 更新 State／Handoff 的正文，以 `checkpoint` 保存，再以 `recover` 或 `recover --compact` 讀回。[保存與恢復](docs/guides/INSTALL.md#保存與恢復)
4. `project trust --knowledge none` 保留反向專案索引的讀取授權並關閉 Knowledge 存取。`project untrust` 撤銷目前 checkout 的索引及 Knowledge 授權，本地 Repository 已保存的記憶仍可讀取。[撤銷授權](docs/guides/INSTALL.md#撤銷授權)

Windows 安裝完成後，從 `scripts/windows/` 雙擊 `start.bat` 即可在背景啟動 Web UI 並開啟瀏覽器，雙擊 `stop.bat` 停止。也可用 `uaml --repo . web` 指定 checkout，使用自訂 Registry 時把 `--registry` 放在 `web` 前面。[Web UI 使用指南](docs/guides/WEB-UI.md)

`uaml --help` 列出所有命令群組，包括 `vault`、`project`、`knowledge`、`registry`、`migration`、`adapter`、`doctor`、`resolve`、`validate`、`checkpoint`、`recover`、`repair`、`web`。唯讀 `validate --knowledge` 可檢查已授權的知識關聯。Repair 與 Fork 的套用需要預覽產生的 `plan_hash`。

明確使用 `project trust --knowledge read` 或 `project trust --knowledge write` 才開放綁定的 Knowledge 子樹。可用 `knowledge add/search/get` 保存及查詢有來源、適用環境與驗證資訊的 Markdown。

完全重複會回傳既有 ID；近似內容需審查後明確保留，版本與環境差異不自動合併。修改筆記先使用 `knowledge propose` 檢視差異，再以 `knowledge apply --expect-plan` 套用；若來源、Vault、目標或知識目錄改變，需重新提案。

`knowledge supersede` 明確選擇舊／替代 ID 及原因，審閱後才套用雙向關聯；保留正文、環境與驗證。未完成交易以 Vault 標記阻擋知識使用，原私有計畫可續做，人工修改則拒絕覆蓋。替代不代表跨版本相容或重新驗證，詳見安裝指南。

獨立 Fork 必須明確指定目標 Vault。流程建立新 Project／Memory ID 與空白狀態，舊記憶只在本機封存，不自動讀取來源 Vault、不搬移私人知識、不繼承 checkout 授權。它不修改 Git Remote 或自動 Commit。

已註冊 Vault 副本的本專案索引分歧會阻擋解析；知識內容分歧在明確知識操作時阻擋。以 `vault compare`（知識加 `--knowledge`）審查，再用 `vault select --expect-comparison` 指定權威。內容改變後須重新審查；工具不自動同步、合併或刪除副本，也不在一般恢復時掃描整個 Vault。

「已設定後不用再輸入 Vault 路徑」是 Registry 的目標；「每次新對話完全自動恢復」另依賴 Agent 入口、權限與實機驗證。

`recover --compact` 提供預設最多 32 KiB 的 JSON 接管證據，保留來源與診斷，優先任務／Blockers／下一步，並明示所有截斷。需要完整資料時依來源檔案與 hash 核對；一般 recover 的介面保持原樣。

恢復以 head_evidence 說明保存前 Commit 與目前 HEAD 的關係；只含指定 UAML 記憶／入口檔案或空提交的祖先歷史不誤報過時。程式碼曾改動再還原、分岔、缺失或超限仍要求審查，Git／實際檔案與完整性檢查不省略。

`adapter --agent all` 預覽 Codex／Claude 的獨立手動入口，`--apply --expect-plan` 建立兩者共用的流程與入口文件。[接管指南](docs/guides/AGENT-GUIDE.md)

`registry audit` 唯讀檢查本機 Registry／已知私有 artifacts 的授權風險，不讀正文、不改 ACL；未知或不完整檢查明示。這是權限稽核，完整安全化仍需作業系統設定與驗收。

`migration check --mode github/local` 檢查來源是否有尚待處理的保存／Git／綁定問題；模式擇一，知識檢查需 --knowledge 與既有 grant。`migration rules` 預覽四檔 bytes 保護規則，明確套用才建立且保留既有自訂檔。工具不複製、推送或自動授權，詳細流程見遷移指南。

## 已驗證的接管與遷移情境

| 情境 | 驗收範圍 |
| --- | --- |
| Windows 10 上的 Codex CLI | 兩次獨立的新對話透過限於合成資料的本機工具保存、恢復同一快照。Windows 原生 shell 路徑受沙箱限制，桌面端與 Windows 11 的新對話驗收待補。[T01 紀錄](docs/verification/ACCEPTANCE-TESTS.md#t01-真實-codex-cli-新對話2026-11-14) |
| Windows 10 到 Windows 11 ARM64 | 全新虛擬機從 GitHub Clone、重新註冊 Vault 並核准 checkout，成功恢復及核對雜湊。[T03 紀錄](docs/verification/ACCEPTANCE-TESTS.md#t03-github-clone-與-windows-11-恢復2026-12-01) |
| Codex → Claude Code → Codex | 雙向接管本輪暫緩。[T02 狀態](docs/verification/ACCEPTANCE-TESTS.md#t02-暫緩) |

## 授權與研究來源

本專案採 [MIT License](LICENSE)。研究參考 Obsidian Mind，但本次僅整理研究與原創設計文件，沒有匯入其程式碼。未來若重用實質程式碼，須保留適用的上游授權通知。
