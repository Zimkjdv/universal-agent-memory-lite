"""Operation metadata for the local browser client and its request validator."""

from . import knowledge


def field(name, label, argument=None, *, kind="text", required=False, **details):
    return {"name": name, "label": label, "argument": argument, "kind": kind,
            "required": required, **details}


def action(group, title, description, command, *fields, writes=None):
    return {"group": group, "title": title, "description": description, "command": command.split(),
            "fields": fields, "writes": writes}


INCLUDE_KNOWLEDGE = field("knowledge", "同時檢查已授權的 Knowledge", "--knowledge", kind="flag")
PLAN_HASH = field("plan_hash", "計畫 SHA-256", "--expect-plan", required=True, placeholder="貼上預覽中的 plan_hash")
VAULT_PATH = field("path", "Vault 目錄", required=True, placeholder=r"D:\Notes\MyVault")
VAULT_ID = field("vault_id", "Vault ID", required=True)
CHECKPOINT_ID = field("transaction", "Checkpoint snapshot ID", "--transaction", required=True)
SUPERSESSION_ID = field("transaction", "替代交易 ID", "--transaction", required=True)
FORK_PLAN_ID = field("proposal", "Fork 計畫 ID", "--proposal", required=True)
NOTE_FILE = field("file", "Markdown 檔案路徑", required=True, placeholder=r"D:\Notes\example.md")
NOTE_ID = field("id", "知識筆記 ID", required=True)
PROPOSAL_ID = field("proposal_id", "修訂提案 ID", required=True)
AGENT = field("agent", "Agent", "--agent", kind="select", required=True, default="codex",
              options={"codex": "Codex", "claude-code": "Claude Code", "all": "Codex 與 Claude Code"})
NATIVE = field("native", "原生短引用（AGENTS.md / CLAUDE.md）", "--native", kind="flag")

ACTIONS = {
    "recover": action("memory", "恢復記憶", "查看已保存的 State、Handoff、雜湊及 Git 診斷。", "recover"),
    "compact": action("memory", "產生交接摘要", "產生有限大小的 JSON，並標出省略的歷史內容。", "recover --compact",
                      field("max_bytes", "UTF-8 預算（bytes）", "--max-bytes", kind="number",
                            default=32768, min=8192, max=65536)),
    "checkpoint": action("memory", "保存 Checkpoint", "更新已編輯的 Markdown、Git 快照和完整性紀錄。", "checkpoint",
                         field("agent", "保存來源", "--agent", default="manual", placeholder="manual"),
                         writes="將寫入此 Repo 的 checkpoint 及對應的本機交易檔案。請先保存已編輯的 Markdown。"),
    "validate": action("memory", "驗證專案記憶", "檢查來源、章節、checkpoint 與 Git 狀態。", "validate", INCLUDE_KNOWLEDGE),
    "repair-preview": action("memory", "預覽 Checkpoint 修復", "檢查中斷交易及可安全完成的目標。", "repair", CHECKPOINT_ID),
    "repair-apply": action("memory", "套用 Checkpoint 修復", "確認預覽 SHA-256 後完成既有交易。", "repair --apply",
                           CHECKPOINT_ID, PLAN_HASH, writes="將根據已核對的本機計畫完成 Checkpoint 修復。"),
    "knowledge-search": action("knowledge", "搜尋知識", "尋找已授權 Vault 中適用於當前環境的筆記。", "knowledge search",
                               field("query", "搜尋關鍵字", required=True, placeholder="例如 Python 或 Windows ACL"),
                               field("os", "作業系統", "--os", placeholder="windows"),
                               field("architecture", "架構", "--architecture", placeholder="x86_64"),
                               field("component", "元件", "--component", placeholder="python"),
                               field("version", "元件版本", "--component-version", placeholder="3.12"),
                               field("status", "狀態", "--status", kind="select",
                                     options={status: status for status in knowledge.STATUSES}),
                               field("limit", "筆數上限", "--limit", kind="number", default=5, min=1, max=20)),
    "knowledge-get": action("knowledge", "讀取筆記", "依 UUID 讀取筆記與驗證證據。", "knowledge get", NOTE_ID),
    "knowledge-add": action("knowledge", "匯入 Markdown", "匯入具有 UAML frontmatter 的本機 Markdown 檔案。", "knowledge add",
                            NOTE_FILE, writes="將先查核格式、授權及重複程度，再於 Vault 新增筆記。"),
    "knowledge-keep": action("knowledge", "保留近似筆記", "確認既有近似候選與 review_hash 後，保留獨立筆記。",
                             "knowledge add --allow-similar", NOTE_FILE,
                             field("review_hash", "候選審閱 SHA-256", "--expect-candidates", required=True),
                             writes="將依這次審閱保留近似筆記。候選已改變時，UAML 會要求重新審閱。"),
    "knowledge-propose": action("knowledge", "準備修訂提案", "從本機 Markdown 產生差異及修訂計畫。", "knowledge propose",
                                NOTE_FILE, writes="這一步會儲存本機私有提案，供之後審閱。"),
    "knowledge-apply": action("knowledge", "套用知識修訂", "核對提案 ID 與預覽 SHA-256 後更新筆記。", "knowledge apply",
                              PROPOSAL_ID, PLAN_HASH,
                              field("allow_similar", "允許已審閱的近似內容", "--allow-similar", kind="flag"),
                              writes="將嘗試套用已審閱的提案，並先保留原本內容。"),
    "supersede-prepare": action("knowledge", "準備知識替代", "建立舊筆記及替代筆記的雙向關聯計畫。", "knowledge supersede",
                                field("old", "舊筆記 ID", "--old", required=True),
                                field("replacement", "替代筆記 ID", "--replacement", required=True),
                                field("reason", "替代理由", "--reason", kind="textarea", required=True),
                                writes="這一步會在目前的本機 Registry 儲存私有交易計畫。"),
    "supersede-review": action("knowledge", "檢查替代計畫", "依交易 ID 重新查看替代內容。", "knowledge supersede",
                               SUPERSESSION_ID),
    "supersede-apply": action("knowledge", "套用知識替代", "確認交易與預覽 SHA-256 後更新雙向關聯。",
                              "knowledge supersede --apply", SUPERSESSION_ID, PLAN_HASH,
                              writes="將按已審閱的計畫更新兩份 Vault 筆記的狀態和連結。"),
    "resolve": action("vault", "檢查專案綁定", "讀取目前 checkout 的 Vault、身份和授權狀態。", "resolve"),
    "vault-init": action("vault", "初始化 Vault", "為已存在的 Vault 目錄建立 UAML 身份。", "vault init", VAULT_PATH,
                         field("name", "Vault 名稱", "--name", required=True),
                         writes="將在指定的現有 Vault 目錄建立 UAML 身份。"),
    "vault-register": action("vault", "註冊 Vault", "將已有 UAML 身份的 Vault 加入本機 Registry。", "vault register",
                             VAULT_PATH, field("select", "指定此副本", "--select", kind="flag"),
                             writes="將更新本機 Registry 裡的 Vault 副本清單或選定狀態。"),
    "vault-relocate": action("vault", "重新定位 Vault", "依既有 ID 登記已搬遷的 Vault 位置。", "vault relocate",
                             VAULT_ID, VAULT_PATH, writes="將核對 Vault ID，然後更新本機 Registry 的位置。"),
    "vault-compare": action("vault", "比較 Vault 副本", "比較已授權副本，取得比較 SHA-256 及差異。", "vault compare",
                            INCLUDE_KNOWLEDGE),
    "vault-select": action("vault", "選定權威副本", "依比較 SHA-256 及路徑確認選擇。", "vault select", VAULT_PATH,
                           field("comparison_hash", "比較 SHA-256", "--expect-comparison", required=True),
                           INCLUDE_KNOWLEDGE, writes="將根據已審閱的結果更新 Registry 的權威副本選擇。"),
    "project-init": action("vault", "初始化專案", "建立 Repository 的可攜綁定、記憶範本及反向索引。", "project init",
                           field("vault_id", "Vault ID", "--vault", required=True),
                           field("name", "專案名稱", "--name", required=True),
                           writes="將為目前 Repo 及指定 Vault 建立 UAML 專案檔案。"),
    "project-trust": action("vault", "授權 Checkout", "設定目前 checkout 對反向索引及 Knowledge 的存取。", "project trust",
                            field("knowledge", "Knowledge 授權", "--knowledge", kind="select", required=True, default="none",
                                  options={"none": "關閉", "read": "唯讀", "write": "讀取與寫入"}),
                            writes="將更新目前 checkout 的本機存取授權。"),
    "project-untrust": action("vault", "撤銷 Checkout 授權", "撤銷此 checkout 對 Vault 與 Knowledge 的存取。", "project untrust",
                              writes="將移除此 checkout 的 Vault 及 Knowledge 授權。"),
    "registry-audit": action("vault", "稽核 Registry 權限", "唯讀檢查本機 Registry 及私有資料的權限。", "registry audit"),
    "registry-init": action("vault", "初始化 Registry", "建立受限的本機 Registry 目錄。", "registry init",
                            writes="將為啟動時指定的 Registry 建立新的私有目錄。"),
    "doctor": action("tools", "診斷工作區", "檢查 Git、Repo、CLI 版本與 Registry 位置。", "doctor"),
    "migration-check": action("tools", "預檢遷移", "檢查現有記憶在 GitHub Clone 或本機複製前的狀態。", "migration check",
                              field("mode", "遷移模式", "--mode", kind="select", required=True, default="github",
                                    options={"github": "GitHub Clone", "local": "本機複製"}), INCLUDE_KNOWLEDGE),
    "migration-preview": action("tools", "預覽 Git 位元組規則", "查看可選的 Git 位元組保護規則。", "migration rules"),
    "migration-apply": action("tools", "套用 Git 位元組規則", "在核對 SHA-256 後套用已審閱的規則。",
                               "migration rules --apply", PLAN_HASH,
                               writes="將在目前 Repo 建立已審閱的 .gitattributes 規則。"),
    "adapter-preview": action("tools", "預覽 Agent 入口", "查看 Codex 或 Claude Code 的入口內容與 SHA-256。",
                              "adapter", AGENT, NATIVE),
    "adapter-apply": action("tools", "套用 Agent 入口", "確認 SHA-256 後建立入口或追加已審閱的原生短引用。",
                            "adapter --apply", AGENT, NATIVE, PLAN_HASH,
                            writes="將按預覽更新目前 Repo 裡的 Agent 入口。原生短引用需選擇相同模式。"),
    "fork-prepare": action("tools", "準備獨立 Fork", "以明確目標 Vault 建立新的專案身份計畫。", "project fork",
                           field("name", "新專案名稱", "--name", required=True),
                           field("vault_id", "目標 Vault ID", "--vault", required=True),
                           writes="將在本機 Registry 儲存私有 Fork 計畫及審閱證據。"),
    "fork-review": action("tools", "檢查 Fork 計畫", "依計畫 ID 重新查看獨立身份預覽。", "project fork", FORK_PLAN_ID),
    "fork-apply": action("tools", "套用獨立 Fork", "確認計畫 SHA-256 後建立獨立綁定。", "project fork --apply",
                         FORK_PLAN_ID, PLAN_HASH, writes="將依已審閱的計畫更新目前 Repo 的身份和 Vault 反向索引。"),
}


def arguments(operation, values):
    """Validate browser fields and encode them as fixed CLI operands."""
    if not isinstance(values, dict) or values.keys() - {item["name"] for item in operation["fields"]}:
        raise ValueError("表單欄位不正確。")
    options, operands = [], []
    for item in operation["fields"]:
        value = values.get(item["name"], item.get("default"))
        label, option = item["label"], item["argument"]
        if item["kind"] == "flag":
            if value is not None and type(value) is not bool:
                raise ValueError(f"{label} 欄位須為布林值。")
            if value:
                options.append(option)
            continue
        if value is None or value == "":
            if item["required"]:
                raise ValueError(f"請填寫{label}。")
            continue
        if item["kind"] == "number":
            if type(value) is not int or not item["min"] <= value <= item["max"]:
                raise ValueError(f"{label}須為 {item['min']} 到 {item['max']} 的整數。")
            value = str(value)
        elif (not isinstance(value, str) or not value.strip() or len(value) > 4096 or
              any(ord(c) < 32 and c not in ("\n", "\r", "\t") for c in value) or
              (item["kind"] != "textarea" and any(c in value for c in "\r\n\t"))):
            raise ValueError(f"{label}須為有效文字。")
        if item["kind"] == "select" and value not in item["options"]:
            raise ValueError(f"{label}選項不正確。")
        if option:
            options.append(f"{option}={value}")
        else:
            operands.append(value)
    return [*operation["command"], *options, *(["--", *operands] if operands else [])]
