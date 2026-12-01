"use strict";

const byId = id => document.getElementById(id);
const sessionToken = readSessionToken();
const pages = {
  overview: ["總覽"],
  memory: ["專案記憶", "恢復、保存或修復已持久化的工作證據。"],
  knowledge: ["知識庫", "查詢、匯入及審閱已授權的本機 Markdown 筆記。"],
  vault: ["Vault 與授權", "管理副本、可攜綁定與目前 checkout 的存取。"],
  tools: ["工具與維護", "診斷工作區，準備遷移、Agent 入口與獨立 Fork。"],
  guide: ["使用指南"],
};
const labels = {
  OK: "可用",
  RESOLVED: "已綁定",
  RECOVERED: "已恢復",
  DEGRADED: "部分可用",
  BINDING_MISSING: "尚未綁定",
  BINDING_INVALID: "綁定有問題",
  CHECKOUT_UNTRUSTED: "尚未授權",
  REGISTRY_MISSING: "Registry 尚未建立",
  VAULT_MISSING: "找不到 Vault",
  VAULT_UNREGISTERED: "Vault 未註冊",
  VAULT_REGISTERED: "已註冊",
  VAULT_INITIALIZED: "已初始化",
  PROJECT_INITIALIZED: "已初始化",
  CHECKPOINT_SAVED: "已保存",
  VALIDATED: "驗證通過",
  VALIDATION_ISSUES: "需要核對",
  REPLICA_CONFLICT: "副本有分歧",
  REPLICA_EQUIVALENT: "副本內容一致",
  KNOWLEDGE_RESULTS: "搜尋完成",
  KNOWLEDGE_FOUND: "已讀取",
  KNOWLEDGE_ADDED: "已匯入",
  KNOWLEDGE_SIMILAR: "近似筆記待審閱",
  KNOWLEDGE_DUPLICATE: "已有相同筆記",
  MIGRATION_CHECKED: "預檢通過",
  MIGRATION_REVIEW_REQUIRED: "遷移待核對",
  MIGRATION_RULES_PREVIEW: "規則待審閱",
  MIGRATION_RULES_INSTALLED: "已套用規則",
  TRUSTED: "已授權",
  CHECKOUT_GRANT_REVOKED: "已撤銷授權",
  CHECKOUT_GRANT_ABSENT: "目前無授權",
};
const accessLabels = { none: "關閉", read: "唯讀", write: "讀取與寫入" };
const state = { page: "overview", config: null, selection: {}, drafts: {}, results: {}, activity: [], busy: false, confirmation: null };

function readSessionToken() {
  const token = /^#session=([A-Za-z0-9_-]{43})$/.exec(location.hash)?.[1];
  if (token) history.replaceState(null, "", location.pathname);
  try {
    if (token) sessionStorage.setItem("uaml-token", token);
    return token || sessionStorage.getItem("uaml-token");
  } catch {
    return token;
  }
}

function node(tag, className, text) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  if (text !== undefined) element.textContent = text;
  return element;
}

function badge(status, ok) {
  return node("span", "status-badge " + (ok ? "ok" : "warn"), labels[status] || status || "需要核對");
}

function showError(message) {
  const banner = byId("app-error");
  banner.hidden = !message;
  banner.textContent = message || "";
}

async function request(path, data) {
  const headers = { "X-UAML-Token": sessionToken };
  const options = { headers, cache: "no-store" };
  if (data) {
    headers["Content-Type"] = "application/json";
    options.method = "POST";
    options.body = JSON.stringify(data);
  }
  const response = await fetch(path, options);
  const result = await response.json();
  if (!response.ok && !result.status) throw new Error("無法取得本機服務的回應。");
  return result;
}

function showPage(page) {
  state.page = Object.hasOwn(pages, page) ? page : "overview";
  byId("crumb").textContent = pages[state.page][0];
  document.querySelectorAll("[data-page]").forEach(link => {
    if (link.dataset.page === state.page) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  });
  byId("overview").hidden = state.page !== "overview";
  byId("guide").hidden = state.page !== "guide";
  byId("operations").hidden = state.page === "overview" || state.page === "guide";
  if (!byId("operations").hidden) renderOperations();
}

function openAction(id, values = {}, autoRun = false) {
  const operation = state.config && state.config.actions[id];
  if (!operation) return;
  const page = operation.group;
  state.selection[page] = id;
  state.drafts[id] = values;
  if (location.hash !== "#" + page) history.pushState(null, "", "#" + page);
  showPage(page);
  window.scrollTo(0, 0);
  if (autoRun) byId("action-form").requestSubmit();
  else (byId("action-fields").querySelector("input,select,textarea") || byId("run-action")).focus();
}

function renderOperations() {
  const [heading, description] = pages[state.page];
  byId("operation-heading").textContent = heading;
  byId("operation-description").textContent = description;
  const select = byId("action-select");
  select.replaceChildren();
  if (!state.config) {
    select.disabled = true;
    byId("run-action").disabled = true;
    byId("results").replaceChildren(node("p", "result-empty", "等待本機工作區資料。"));
    return;
  }
  select.disabled = false;
  const actions = Object.entries(state.config.actions).filter(([, operation]) => operation.group === state.page);
  for (const [id, operation] of actions) {
    const option = node("option", "", operation.title);
    option.value = id;
    select.append(option);
  }
  select.value = state.selection[state.page] || actions[0][0];
  renderForm(select.value);
  renderResult();
}

function renderForm(id) {
  const operation = state.config.actions[id];
  state.selection[state.page] = id;
  byId("action-title").textContent = operation.title;
  byId("action-description").textContent = operation.description;
  byId("action-type").textContent = operation.writes ? "需確認寫入" : "唯讀操作";
  byId("action-type").className = "status-badge " + (operation.writes ? "warn" : "neutral");
  const fields = byId("action-fields");
  fields.replaceChildren();
  const draft = state.drafts[id] || {};
  for (const field of operation.fields) {
    const label = node("label", "", field.label);
    const selected = draft[field.name] ?? field.default;
    let control;
    if (field.kind === "select") {
      control = node("select");
      if (!field.required) {
        const any = node("option", "", "不限");
        any.value = "";
        control.append(any);
      }
      for (const [value, title] of Object.entries(field.options)) {
        const option = node("option", "", title);
        option.value = value;
        control.append(option);
      }
    } else if (field.kind === "textarea") {
      control = node("textarea");
    } else {
      control = node("input");
      control.type = field.kind === "flag" ? "checkbox" : field.kind === "number" ? "number" : "text";
    }
    control.id = "field-" + field.name;
    control.name = field.name;
    label.htmlFor = control.id;
    if (field.kind === "flag") {
      label.className = "flag-line";
      control.checked = selected === true;
      label.prepend(control);
      fields.append(label);
      continue;
    }
    if (field.kind === "number") {
      control.min = field.min;
      control.max = field.max;
      control.step = 1;
    } else if (field.kind !== "select") {
      control.maxLength = 4096;
    }
    if (field.placeholder) control.placeholder = field.placeholder;
    control.required = field.required;
    if (selected !== undefined && selected !== null) control.value = selected;
    const holder = node("div");
    const wrap = field.kind === "select" ? node("div", "select-wrap") : holder;
    holder.append(label);
    if (wrap !== holder) holder.append(wrap);
    wrap.append(control);
    fields.append(holder);
  }
  byId("run-action").textContent = operation.writes ? "審閱並執行" : "執行操作";
  byId("run-action").disabled = state.busy;
}

function formValues(operation) {
  const values = {};
  for (const field of operation.fields) {
    const input = byId("field-" + field.name);
    if (field.kind === "flag") values[field.name] = input.checked;
    else if (input.value !== "") values[field.name] = field.kind === "number" ? Number(input.value) : input.value;
  }
  return values;
}

function information(rows) {
  const list = node("dl", "detail-list");
  for (const [label, value] of rows) {
    if (value === null || value === undefined || value === "") continue;
    const item = node("div");
    item.append(node("dt", "", label), node("dd", "", value));
    list.append(item);
  }
  return list;
}

function askConfirmation(id, values) {
  const operation = state.config.actions[id];
  const rows = [["操作", operation.title], ["Repository", state.repo], ["Registry", state.config.registry]];
  for (const field of operation.fields) {
    const value = values[field.name];
    if (value === undefined || field.kind === "flag" && !value) continue;
    rows.push([field.label, field.kind === "flag" ? "已選擇" : (field.options?.[value] || value)]);
  }
  byId("confirm-description").textContent = operation.writes;
  byId("confirm-values").replaceChildren(...information(rows).children);
  state.confirmation = { id, values };
  byId("confirm-dialog").showModal();
  byId("cancel-write").focus();
}

function details(title, text, open = false) {
  const box = node("details");
  box.open = open;
  box.append(node("summary", "", title), node("pre", "", text));
  return box;
}

function smallAction(text, id, values) {
  const button = node("button", "button soft mini", text);
  button.type = "button";
  button.addEventListener("click", () => openAction(id, values));
  return button;
}

function followUps(entry) {
  const { id, value, vals } = entry;
  const hash = value.plan_hash;
  const plan = { plan_hash: hash };
  const links = node("div", "operation-links");
  if (id === "vault-init" && value.status === "VAULT_INITIALIZED") {
    links.append(smallAction("註冊此 Vault", "vault-register", { path: vals.path }));
  }
  if (id === "vault-register" && value.vault_id) {
    links.append(smallAction("初始化專案", "project-init", { vault_id: value.vault_id }));
  }
  if (id === "project-init" && value.status === "PROJECT_INITIALIZED") {
    links.append(smallAction("開啟授權表單", "project-trust", {}));
  }
  if (id === "repair-preview" && hash && value.status === "REPAIR_PREVIEW") {
    links.append(smallAction("開啟修復套用表單", "repair-apply", { ...plan, transaction: vals.transaction }));
  }
  if (id === "migration-preview" && hash) links.append(smallAction("開啟規則套用表單", "migration-apply", plan));
  if (id === "adapter-preview" && hash) {
    links.append(smallAction("開啟入口套用表單", "adapter-apply", { ...plan, agent: vals.agent, native: vals.native }));
  }
  if (["fork-prepare", "fork-review"].includes(id) && hash && value.fork_id) {
    links.append(smallAction("開啟 Fork 套用表單", "fork-apply", { ...plan, proposal: value.fork_id }));
  }
  if (["supersede-prepare", "supersede-review"].includes(id) && hash && value.transaction_id) {
    links.append(smallAction("開啟替代套用表單", "supersede-apply", { ...plan, transaction: value.transaction_id }));
  }
  if (id === "knowledge-propose" && hash && value.proposal_id) {
    links.append(smallAction("開啟修訂套用表單", "knowledge-apply", { ...plan, proposal_id: value.proposal_id }));
  }
  if (id === "knowledge-add" && value.review_hash) {
    links.append(smallAction("開啟近似筆記審閱表單", "knowledge-keep", { file: vals.file, review_hash: value.review_hash }));
  }
  if (id === "vault-compare" && value.comparison_hash) {
    links.append(smallAction("開啟權威副本表單", "vault-select",
      { comparison_hash: value.comparison_hash, knowledge: vals.knowledge }));
  }
  return links;
}

function noteCard(note, showGet = true) {
  const card = node("div", "note-row");
  card.append(node("h3", "", note.metadata?.title || note.id),
    node("p", "", [note.metadata?.status, note.id, note.truncated ? "摘錄已截斷" : ""].filter(Boolean).join(" · ")));
  if (note.untrusted_markdown) card.append(details("查看歷史筆記", note.untrusted_markdown, !showGet));
  if (showGet) card.append(smallAction("開啟筆記", "knowledge-get", { id: note.id }));
  return card;
}

function memorySources(sources) {
  const section = node("div");
  sources.forEach((source, index) => {
    const text = source.untrusted_markdown ?? (source.sections || [])
      .map(part => "## " + part.title + "\n" + part.untrusted_markdown + (part.truncated ? "\n[已截斷]" : "")).join("\n\n");
    const title = (source.metadata?.kind === "handoff" ? "Handoff" : "Project State") +
      " · " + (source.checkpoint_verified ? "快照相符" : "完整性待核對");
    const box = details(title, text || "這個來源沒有可顯示的摘錄。", index === 0);
    box.append(information([["路徑", source.path], ["SHA-256", source.sha256],
      ["Git 證據", source.head_evidence?.status], ["摘錄", source.truncated ? "已截斷" : null]]));
    section.append(box);
  });
  return section;
}

function reviewDetails(value) {
  const body = node("div");
  if (value.actions?.length) {
    body.append(details("計畫動作", value.actions.map(change => change.action + "  " + change.path).join("\n"), true));
  }
  if (value.copies?.length) {
    body.append(details("副本比較", value.copies.map(copy => copy.status + "  " + copy.path).join("\n"), true));
  }
  if (value.candidates?.length) {
    const candidates = value.candidates.map(candidate => candidate.path || (candidate.id + " · " + candidate.score));
    body.append(details("候選項目", candidates.join("\n"), true));
  }
  if (value.untrusted_diff) body.append(details("查看審閱差異", value.untrusted_diff, true));
  if (value.diff_truncated) {
    body.append(node("p", "result-kicker", "差異已截斷。套用前請核對下列本機審閱檔案。"));
    const paths = value.review_payloads || [value.review_payload].filter(Boolean);
    if (paths.length) body.append(details("本機審閱檔案", paths.join("\n"), true));
  }
  if (Array.isArray(value.diff)) body.append(details("查看審閱差異", JSON.stringify(value.diff, null, 2)));
  if (value.files && !Array.isArray(value.files)) {
    for (const [path, text] of Object.entries(value.files)) {
      if (typeof text === "string") body.append(details(path, text));
    }
  }
  return body;
}

function renderResult() {
  const panel = byId("results");
  const head = node("div", "result-head");
  head.append(node("h2", "", "操作結果"));
  panel.replaceChildren(head);
  const entry = state.results[state.page];
  if (state.busy && state.pendingGroup === state.page) {
    panel.append(node("div", "result-empty", "正在執行本機操作…"));
    return;
  }
  if (!entry) {
    panel.append(node("div", "result-empty", "執行操作後會在這裡顯示證據與診斷。"));
    return;
  }
  const { value, ok, title } = entry;
  head.append(badge(value.status, ok));
  panel.append(node("p", "result-title", title), node("p", "result-kicker", value.status));
  if (value.diagnostics?.length) {
    const issues = node("ul", "diagnostics");
    for (const issue of value.diagnostics) {
      const item = node("li");
      item.append(node("code", "", issue.code || "診斷"), node("span", "", issue.message || issue.path || "請核對執行環境。"));
      issues.append(item);
    }
    panel.append(issues);
  }
  const git = value.git?.snapshot;
  const rows = information([
    ["Vault ID", value.vault_id || value.binding?.identity?.vault_id || value.binding?.binding?.vault_id],
    ["專案 ID", value.project?.id || value.project_id || value.binding?.project_id],
    ["快照 ID", value.snapshot_id || value.sources?.[0]?.metadata?.snapshot_id],
    ["計畫 SHA-256", value.plan_hash], ["審閱 SHA-256", value.review_hash], ["比較 SHA-256", value.comparison_hash],
    ["交易／提案 ID", value.transaction_id || value.proposal_id || value.fork_id],
    ["筆記 ID", value.id], ["Git 分支", git?.branch], ["Git HEAD", git?.head],
    ["符合筆記", value.total_matches], ["掃描完整", typeof value.complete === "boolean" ? (value.complete ? "是" : "否") : null],
  ]);
  if (rows.children.length) panel.append(rows);
  if (value.budget?.truncated) {
    panel.append(node("p", "result-kicker", "交接摘要已達到輸出限制。請核對來源檔案與 JSON 內的省略資訊。"));
  }
  if (value.next_step) panel.append(node("p", "result-kicker", value.next_step));
  if (value.sources?.length) panel.append(memorySources(value.sources));
  if (value.results?.length || value.untrusted_markdown) {
    const notes = node("div", "note-list");
    for (const note of value.results || [value]) notes.append(noteCard(note, Boolean(value.results)));
    panel.append(notes);
  }
  if (value.checks?.length) {
    panel.append(details("檢查項目", value.checks.map(check => check.area + "  " + check.status).join("\n"), true));
  }
  const reviews = reviewDetails(value);
  if (reviews.children.length) panel.append(reviews);
  const links = followUps(entry);
  if (links.children.length) panel.append(links);
  const raw = JSON.stringify(value, null, 2);
  const drawer = details("顯示原始 JSON", raw);
  const controls = node("div", "raw-tools");
  const copy = node("button", "button soft mini", "複製 JSON");
  copy.type = "button";
  copy.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(raw);
      copy.textContent = "已複製";
    } catch {
      const range = document.createRange();
      range.selectNodeContents(drawer.querySelector("pre"));
      const selection = getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      copy.textContent = "已選取，請手動複製";
    }
  });
  controls.append(copy);
  drawer.append(controls);
  panel.append(drawer);
}

function renderActivity() {
  const section = byId("activity");
  byId("activity-count").textContent = state.activity.length + " 筆";
  if (!state.activity.length) return;
  section.className = "activity-rows";
  section.replaceChildren();
  state.activity.forEach(entry => {
    const row = node("div", "activity-row");
    const right = node("div", "activity-meta");
    const time = node("time", "", entry.time.toLocaleTimeString("zh-TW", { hour: "2-digit", minute: "2-digit" }));
    time.dateTime = entry.time.toISOString();
    right.append(badge(entry.value.status, entry.ok), time);
    row.append(node("span", "", entry.title), right);
    section.append(row);
  });
}

function setWorkspace(doctor, binding) {
  const repo = doctor.repository_root || state.config.repo;
  state.repo = repo;
  byId("repo-label").textContent = repo.split(/[\\/]/).filter(Boolean).pop() || repo;
  byId("scope-repo").textContent = repo;
  byId("scope-registry").textContent = state.config.registry;
  const stateLabel = byId("binding-state");
  stateLabel.textContent = labels[binding.status] || binding.status || "查詢中";
  stateLabel.className = "status-badge " + (binding.status === "RESOLVED" ? "ok" : binding.status ? "warn" : "neutral");
  byId("git-branch").textContent = doctor.git?.snapshot?.branch || (doctor.git ? "Detached HEAD" : "—");
  byId("knowledge-state").textContent = accessLabels[binding.access?.knowledge_access] ||
    (binding.status === "RESOLVED" ? "關閉" : binding.status ? "尚未授權" : "—");
}

async function refreshWorkspace() {
  if (!state.config || byId("refresh").disabled) return;
  byId("refresh").disabled = true;
  try {
    const [doctor, binding] = await Promise.all(["doctor", "resolve"].map(action => request("/api/run", { action })));
    setWorkspace(doctor.result || doctor, binding.result || binding);
  } catch {
    setWorkspace({}, { status: "無法載入" });
    showError("無法讀取本機工作區。請確認 UAML Web UI 仍在執行。");
  } finally {
    byId("refresh").disabled = false;
  }
}

async function runAction(id, vals, confirmed = false) {
  if (state.busy) return;
  const operation = state.config.actions[id];
  state.busy = true;
  state.pendingGroup = operation.group;
  byId("run-action").disabled = true;
  if (state.page === operation.group) renderResult();
  let response;
  try {
    response = await request("/api/run", { action: id, values: vals, confirmed });
  } catch {
    response = { status: "WEB_UNAVAILABLE", diagnostics: [{ code: "WEB_UNAVAILABLE", message: "無法取得本機服務回應。" }] };
  }
  const entry = { id, vals, title: operation.title, value: response.result || response, ok: response.ok === true, time: new Date() };
  state.results[operation.group] = entry;
  state.activity.unshift(entry);
  state.activity = state.activity.slice(0, 8);
  state.busy = false;
  byId("run-action").disabled = false;
  if (state.page === operation.group) renderResult();
  renderActivity();
  if (operation.writes) refreshWorkspace();
}

document.addEventListener("click", event => {
  const button = event.target.closest("button[data-action]");
  if (!button) return;
  openAction(button.dataset.action, {}, button.dataset.run === "true");
});
byId("action-select").addEventListener("change", event => renderForm(event.target.value));
byId("action-fields").addEventListener("input", () => {
  const id = byId("action-select").value;
  if (state.config?.actions[id]) state.drafts[id] = formValues(state.config.actions[id]);
});
byId("action-form").addEventListener("submit", event => {
  event.preventDefault();
  const id = byId("action-select").value;
  const operation = state.config?.actions[id];
  if (!operation || state.busy) return;
  const values = formValues(operation);
  state.drafts[id] = values;
  if (operation.writes) askConfirmation(id, values);
  else runAction(id, values);
});
byId("cancel-write").addEventListener("click", () => byId("confirm-dialog").close());
byId("confirm-dialog").addEventListener("close", () => { state.confirmation = null; });
byId("confirm-write").addEventListener("click", () => {
  const confirmation = state.confirmation;
  if (!confirmation) return;
  byId("confirm-dialog").close();
  runAction(confirmation.id, confirmation.values, true);
});
byId("refresh").addEventListener("click", () => { showError(); refreshWorkspace(); });
for (const id of ["open-scope", "guide-scope"]) {
  byId(id).addEventListener("click", () => byId("scope-dialog").showModal());
}
byId("close-scope").addEventListener("click", () => byId("scope-dialog").close());

function fromLocation() {
  showPage(location.hash.slice(1) || "overview");
}
window.addEventListener("hashchange", () => {
  if (location.hash.startsWith("#session=")) location.reload();
  else fromLocation();
});
fromLocation();

async function startWorkspace() {
  if (!sessionToken) {
    showError("請使用終端機印出的完整啟動網址開啟工作區。");
    return;
  }
  const config = await request("/api/config");
  if (!config.actions) throw new Error("工作階段已失效。請使用終端機印出的完整啟動網址。");
  state.config = config;
  byId("app-version").textContent = config.version;
  setWorkspace({}, {});
  fromLocation();
  refreshWorkspace();
}

startWorkspace().catch(error => showError(error.message || "無法連線到本機 UAML。"));
