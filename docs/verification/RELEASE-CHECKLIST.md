# 建置與發布前檢查

目前產品仍為 `0.1.0.dev0`，沒有正式 release。本指南建立可安裝性證據，不是發布授權；CI 不 push、上傳 PyPI、建立 tag 或 GitHub release。

## 建置及離線安裝驗證

僅在專案隔離環境安裝建置依賴；runtime 仍只有 PyYAML，dev extra 的 build／setuptools 不會強制安裝到一般使用者環境。

```powershell
.\.venv\Scripts\python.exe -m pip install -e '.[dev]'
.\.venv\Scripts\python.exe -m build --no-isolation
.\.venv\Scripts\python.exe -m pip download --only-binary=:all: --dest .uaml-local/wheelhouse 'PyYAML>=6.0.2,<7'
.\.venv\Scripts\python.exe scripts/verify_distribution.py --dist dist --wheelhouse .uaml-local/wheelhouse
```

`build` 預設先建 sdist，再從該 sdist 建 wheel；本地 --no-isolation 使用已準備的 dev 環境。這可檢查是否漏掉建置必需檔案。[PyPA 建置說明](https://packaging.python.org/en/latest/tutorials/packaging-projects/) 提供格式背景。重跑前使用只含本次版本的一個 wheel／一個 tar.gz 的新目錄（可改 --outdir／--dist）；驗證器不清除既有成果或挑選模糊的多版本檔案。

驗證器先檢查檔案路徑／大小／重複項、全部 uaml 模組、Name／Version／Requires-Python／runtime dependencies、MIT 授權原文、console entry point，以及 sdist 的程式碼／測試／指南。wheel 模組與 sdist 來源檔逐一比對目前 checkout 的原始 bytes，並拒絕指定清單以外的套件檔案。sdist 收錄 `docs/guides/`、`docs/design/`、`docs/planning/`、`docs/verification/` 中的 Markdown，並排除 `docs/memory/` 的專案記憶。上傳前仍需審查來源本身的公開範圍。

驗證器先將 wheel 和 sdist 各複製到臨時目錄，單一封裝檔上限 17 MiB。內容核對、安裝與 SHA-256 使用這次取得的副本，驗證結束前重核對相同副本。接著建立臨時 venv，停用 user site／PYTHONPATH／舊 UAML_HOME／pip index，僅從指定本地 wheelhouse 安裝 wheel 與 runtime。確認 uaml 的 module path 在新 venv、版本及 console script 正確，執行 pip check、隔離示範與完整測試。測試從 Repository 載入測試程式，uaml runtime 來自新 wheel；不使用 editable source。所有示範／Repo／Vault／Registry 為臨時 fixtures。

DISTRIBUTION_VERIFIED 才表示本次步驟成功，並列出兩份 artifact SHA-256；任一步失敗回傳 DISTRIBUTION_FAILED／非零 exit。pip download 與建置工具安裝需要套件來源，實際乾淨 venv 的安裝／驗證流程不連 index。驗證結束清理工具自己建立的臨時 venv；不刪 dist、wheelhouse 或使用者資料。

## GitHub Actions

[CI workflow](../../.github/workflows/ci.yml) 在 main／codex 分支 push、pull_request 或手動觸發，矩陣為 Windows hosted runner／Ubuntu × Python 3.11／3.12。它建置 artifact，下載 runtime wheelhouse，再執行同一離線安裝驗證與完整測試，不重複執行另一套等價 suite。

官方 checkout／setup-python Actions 以 SHA 固定（已核對 v7 公開標籤），權限只有 contents: read，checkout 不持久保存憑證。沒有 secrets、發布憑證、安裝後背景服務或其他 Agent 設定。官方來源：[checkout](https://github.com/actions/checkout)、[setup-python](https://github.com/actions/setup-python)。更新 SHA 前需核對官方版本及 runner 相容性。

Windows hosted runner 不等於使用者的 Windows 11；Linux suite 的 Windows 專用案例預期 skip，仍需分開記錄結果。CI 成功不替代真實 Codex／Claude 對話、第二台使用者環境、ACL 全面強化或實際 GitHub／Vault 同步。未取得 run 結果前只可記錄「workflow 已建立」，不能宣稱 CI 通過。

## 正式版本閘門

### 開發版封裝預檢（2026-12-02）

以 `0.1.0.dev0` 的確切提交 `aeb95f3120e917385ca1dee233d697956480c802` 建置。四組均從 sdist 建 wheel、核對封裝內容、在全新 venv 離線安裝，並通過 `pip check`、示範及完整測試。下表列出各組實際驗證的 artifact SHA-256。[完整 CI](https://github.com/Zimkjdv/universal-agent-memory-lite/actions/runs/46684922382)

| 環境 | 測試結果 | wheel SHA-256 | sdist SHA-256 |
| --- | --- | --- | --- |
| [windows-latest / Python 3.11](https://github.com/Zimkjdv/universal-agent-memory-lite/actions/runs/46684922382/job/142776338267) | 385 通過、5 跳過 | `ac9b6431489fbe9c45c9750425dfdd9b82ba3dc4e7727d839436d26f93f9af2b` | `cb40773caeafc994243732dcb9ec74cfb4506b3bf835821ef144886152be758a` |
| [windows-latest / Python 3.12](https://github.com/Zimkjdv/universal-agent-memory-lite/actions/runs/46684922382/job/142776338890) | 385 通過、5 跳過 | `09887d5b3f0a9306014e557d80f440d8cefa1bd3876559348fa06b4b42191db1` | `23611d191d886c4573a3d5e144a491a1231f2b6f0f02e093f2ec614bdc89fd89` |
| [ubuntu-latest / Python 3.11](https://github.com/Zimkjdv/universal-agent-memory-lite/actions/runs/46684922382/job/142776339275) | 379 通過、11 跳過 | `ce59d4c277a6b81f671b1f11040035c6696ebeacd9b75f5ade09d5f3f12660df` | `c5bf691162dc3ce0c0db447fc1008e218272a8a2bd471e311940a2b7863c45b4` |
| [ubuntu-latest / Python 3.12](https://github.com/Zimkjdv/universal-agent-memory-lite/actions/runs/46684922382/job/142776339029) | 379 通過、11 跳過 | `f16ee3a1d2df2484120a50178f5a8bcc0c073a4408c8c9bc436b36997bdd39fb` | `669989b5d3df3bf66072fd8d72059341208e20a053fe7ea68e6fd1b76db3cfb3` |

本機也從該提交的 Git archive 重建並核對公開清單。主分支快照及封裝沒有驗收分支所用的合成 Vault 壓縮檔、專案記憶、私有 Registry 或交易資料。本機重建的 wheel SHA-256 為 `0a20f666c992397aed1a89fcf48c332468eb5fd418d86a9462f3edcea26229d9`，sdist 為 `07632c71be3d0e6df29ec723f22e2a5de021426d04b4462ec919b8b5426ddb69`。

上述結果對應開發版快照。首版提交要等待必要驗收、版本核准與明確發布授權，並以指定的正式提交重建及逐組核對。

### MVP 與首版文件審核（2026-12-01）

目前雛形使用 MIT，`pyproject.toml` 與 `uaml.__version__` 均為 `0.1.0.dev0`。已逐項核對 D01–D13、FR-01–FR-14 的驗收對照，以及安裝、接管、Binding、遷移、安全與故障排除指南。14 項功能需求均能追溯到正式情境。13 個情境已有通過證據，其餘情境的發布影響如下。[決策審核](../planning/DECISIONS.md#d01d13-規格審核2026-12-01) · [驗收盤點](ACCEPTANCE-TESTS.md#windows-與跨機證據盤點2026-12-01)

| 待驗收情境 | 影響的功能需求 | 目前證據和缺口 |
| --- | --- | --- |
| T01 新對話恢復 | FR-01、FR-06、FR-07、FR-11 | 真實 Windows 10 Codex CLI 已完成受限 fixture。Windows 11 桌面及原生 shell 待補。 |
| T02 雙向接管 | FR-06、FR-11 | Claude Code 依使用者指示暫緩。 |
| T16 改名與 Fork | FR-02、FR-05、FR-14 | 本機改名和 Fork 契約已驗證。實際 GitHub Fork 待可用帳號／組織。 |

安裝與故障排除已走完試用、保存、恢復及撤權；接管文件列出選配入口和原生權限限制。Binding、遷移和安全指南的 Linux／Windows 與實機邊界可回到原驗收紀錄。MVP 文件審核已完成。正式發布提交需補齊上表證據並取得發布授權。

- 將 [驗收表](ACCEPTANCE-TESTS.md) 的 required 情境逐項補齊實機證據；unknown／not_run 不視為 passed。
- 核對 [Roadmap](../planning/ROADMAP.md)、已知限制、公開資料及授權；核准版本後同時更新 pyproject 與 uaml.__version__，再重新建置驗證。
- 對要發布的確切 Commit 取得完整 CI 與 artifact hash；確認 artifact 沒有私有 Registry／Vault／計畫／憑證。
- 更新 CHANGELOG，確認安裝、接管、遷移、故障排除及安全說明符合實際行為。
- 只有取得明確發布授權後，才執行 tag、release 或 PyPI 上傳；本輪不包含這些動作。
