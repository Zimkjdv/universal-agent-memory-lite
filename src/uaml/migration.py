"""Local, read-only migration preflight plus opt-in byte-preserving Git rules."""
import os
from itertools import islice
from pathlib import Path

from .binding import load_project
from .errors import UamlError
from .formats import digest, identifier, json_bytes, parse_json, read_bytes
from .knowledge import authorize, check_read_stamp, read_stamp, scan
from .paths import local_key, require_private_registry, unlinked_directory, unlinked_file
from .project_memory import require_no_pending_checkpoint
from .recovery import recover_snapshot, verify_memory_evidence
from .storage import lock, write
from .validation import relations, sections

RULES = {".uaml/.gitattributes": b"project.yaml -text\n",
         "docs/memory/.gitattributes": b"PROJECT-STATE.md -text\nHANDOFF.md -text\ncheckpoint.json -text\n"}


def rules(git, apply=False, expected_plan=None):
    _, manifest_raw = load_project(git)
    if apply:
        if not expected_plan:
            raise UamlError("PLAN_REQUIRED", "Preview migration rules, then pass --expect-plan.")
        with lock(unlinked_file(git.root, ".uaml/write.lock")):
            preview = rules(git)
            if preview["status"] == "MIGRATION_RULE_CONFLICT":
                raise UamlError("MIGRATION_RULE_CONFLICT", "Preserve existing attribute rules and review manually; no overwrite performed.")
            if all(a["action"] == "keep" for a in preview["actions"]):
                return {**preview, "status": "MIGRATION_RULES_INSTALLED"}
            if preview["plan_hash"] != expected_plan:
                raise UamlError("WRITE_CONFLICT", "Rule targets, binding or checkout changed; preview again.")
            for action in preview["actions"]:
                if action["action"] == "create":
                    write(unlinked_file(git.root, action["path"]), RULES[action["path"]], None)
        return {**preview, "status": "MIGRATION_RULES_INSTALLED",
                "next_step": "Review and commit the two rule files yourself before the next memory checkpoint; no Git index/config was changed."}
    actions = []
    for relative, payload in RULES.items():
        try:
            prior = read_bytes(unlinked_file(git.root, relative))
        except UamlError as exc:
            if exc.code != "MEMORY_MISSING":
                raise
            prior = None
        actions.append({"path": relative, "action": "create" if prior is None else ("keep" if prior == payload else "conflict"),
                        "before_hash": digest(prior) if prior is not None else None, "after_hash": digest(payload)})
    return {"status": "MIGRATION_RULE_CONFLICT" if any(a["action"] == "conflict" for a in actions) else "MIGRATION_RULES_PREVIEW",
            "plan_hash": digest(json_bytes({"git": git.identity(), "manifest": digest(manifest_raw), "actions": actions})),
            "actions": actions, "files": {p: raw.decode("ascii") for p, raw in RULES.items()},
            "next_step": "Review --apply --expect-plan to create only missing per-directory rules; existing different rules are preserved."}


def pending_checkpoints(registry_path, git, project_id):
    require_private_registry(registry_path)
    folder = unlinked_directory(registry_path.parent, "transactions")
    if not folder.exists():
        return []
    pending = []
    with os.scandir(folder) as stream:
        entries = list(islice(stream, 1025))
    if len(entries) > 1024:
        raise UamlError("JOURNAL_SCAN_LIMIT", "Journal preflight exceeded 1024 entries; review unfinished work before moving.")
    for entry in entries:
        if not entry.name.endswith(".json"):
            continue
        path = unlinked_file(registry_path.parent, f"transactions/{entry.name}")
        value = parse_json(read_bytes(path))
        identifier(value.get("project_id"))
        if (type(value.get("schema_version")) is not int or value["schema_version"] not in (1, 2) or
                not isinstance(value.get("repository_root"), str) or not Path(value["repository_root"]).is_absolute() or
                value.get("status") not in ("prepared", "complete")):
            raise UamlError("JOURNAL_INVALID", "A local checkpoint journal has unknown identity/status; inspect it before moving.")
        if value["project_id"] == project_id and local_key(Path(value["repository_root"])) == local_key(git.root):
            if value.get("status") != "complete":
                pending.append(entry.name)
    return sorted(pending)


def checkout_attribute_issue(git, memory_paths):
    allowed = {"text": (b"unset",), "filter": (b"unspecified", b"unset"),
               "working-tree-encoding": (b"unspecified", b"unset")}
    expected = {(path.encode("utf-8"), attr.encode("ascii")): values
                for path in memory_paths for attr, values in allowed.items()}
    raw = git.run("check-attr", "-z", *allowed, "--", *memory_paths)
    fields = raw.removesuffix(b"\0").split(b"\0")
    if not raw.endswith(b"\0") or len(fields) != 3 * len(expected):
        return ("CHECKOUT_ATTRIBUTES_UNVERIFIED", "Git did not provide complete checkout attribute evidence for the memory paths.")
    rows = list(zip(fields[::3], fields[1::3], fields[2::3], strict=True))
    if {(path, attr) for path, attr, _ in rows} != expected.keys():
        return ("CHECKOUT_ATTRIBUTES_UNVERIFIED", "Git did not provide unique checkout attributes for the expected memory paths.")
    if any(value not in expected[path, attr] for path, attr, value in rows):
        return ("CHECKOUT_TRANSFORM", "Local attributes still enable conversion/filter/encoding for memory; inspect overrides before moving.")
    return None


def check(git, registry_path, mode, include_knowledge=False):
    if mode not in ("github", "local"):
        raise UamlError("COMMAND_INVALID", "Migration mode must be github or local.")
    recovery, manifest, memory_evidence = recover_snapshot(git, registry_path, body_limit=None)
    if manifest is None:
        issue = recovery["diagnostics"][0]
        raise UamlError(issue["code"], issue["message"])
    observation = recovery["git"]
    if observation is None:
        raise UamlError("GIT_UNVERIFIED", "Migration requires a current Git observation; review Git and retry.")
    baseline = {key: observation["snapshot"][key] for key in ("head", "branch", "upstream")}
    head = baseline["head"]

    def local_upstream_tip():
        if mode == "github" and baseline["upstream"]:
            return git.run("rev-parse", "--verify", "@{upstream}^{commit}", optional=True)
        return None

    tracking_tip = local_upstream_tip()
    checks, diagnostics = [], []

    def record(area, passed, code, message):
        checks.append({"area": area, "status": "PASS" if passed else "REVIEW"})
        if not passed:
            diagnostics.append({"code": code, "message": message})

    record("binding", recovery["binding"]["status"] == "RESOLVED", recovery["binding"]["status"],
           "Resolve the authorized source Vault association before migration; never create a replacement or inherit a new checkout grant.")
    record("checkpoint", len(recovery["sources"]) == 2 and all(s["checkpoint_verified"] for s in recovery["sources"]),
           "MEMORY_INCOMPLETE", "Save/repair a complete matching State/Handoff/checkpoint before moving.")
    for diagnostic in recovery["diagnostics"]:
        if diagnostic["code"] != "STALE_MEMORY":
            diagnostics.append(diagnostic)
    memory_paths = [".uaml/project.yaml", *(manifest["memory"][key] for key in ("project_state", "handoff", "checkpoint"))]
    artifacts = []
    for relative in memory_paths:
        file_hash = memory_evidence.get(relative)
        if file_hash is None:
            continue
        try:
            committed = git.run("show", f"{head}:{relative}", optional=True) if head else None
            same = committed is not None and digest(committed) == file_hash
            artifacts.append({"path": relative, "sha256": file_hash, "present_in_head": committed is not None, "same_as_head": same})
            if mode == "github":
                record(relative, same, "MEMORY_NOT_COMMITTED_EXACTLY", "Commit the current byte-exact memory files; clone cannot include uncommitted or normalized content.")
        except UamlError as exc:
            diagnostics.append({**exc.diagnostic(), "path": relative})
    for source in recovery["sources"]:
        diagnostics.extend(sections(source["untrusted_markdown"], source["metadata"]["kind"], source["path"]))
        differences = set(source["git_differences"])
        record(source["metadata"]["kind"] + "_freshness", not differences, "STALE_MEMORY", "Current branch, code history or working content differs from saved memory; review and checkpoint current facts.")
    changes = observation["changes"]
    record("working_tree", mode == "local" or not changes, "WORKTREE_NOT_IN_CLONE", "GitHub clone omits local changes; commit/push intended work or choose local-copy mode.")
    if mode == "local":
        identity = git.identity()
        record("git_directory", Path(identity["git_directory"]).is_relative_to(git.root), "EXTERNAL_GIT_DIRECTORY",
               "This checkout depends on external Git metadata (for example a worktree); copying this folder alone is insufficient.")
    else:
        for relative, payload in RULES.items():
            committed = git.run("show", f"{head}:{relative}", optional=True) if head else None
            record(relative + "_rules", committed is not None and committed.replace(b"\r\n", b"\n") == payload,
                   "BYTE_RULES_UNVERIFIED", "Commit the reviewed UAML per-directory -text rules, or manually review existing custom attributes; byte hashes must survive checkout conversion.")
        issue = checkout_attribute_issue(git, memory_paths)
        record("checkout_attributes", issue is None, *(issue or ("", "")))
        record("local_tracking_ref", bool(head and tracking_tip and tracking_tip.strip() == head.encode("ascii")), "PUSH_EVIDENCE_MISSING",
               "No matching local upstream evidence; review/push intended commits. This check never contacts the remote server.")
    try:
        pending = pending_checkpoints(registry_path, git, manifest["project"]["id"])
        record("local_journals", not pending, "CHECKPOINT_TRANSACTION_PENDING", "Finish/review prepared checkpoint journals before leaving their original private payloads behind.")
    except (UamlError, OSError) as exc:
        diagnostics.append(exc.diagnostic() if isinstance(exc, UamlError) else {"code": "JOURNAL_READ_FAILED", "message": "Cannot inspect local journals; preflight is incomplete."})
    tracked = git.run("ls-files", "-z").decode("utf-8", errors="replace").split("\0")
    suspected = [p for p in tracked if p and (Path(p).name == "registry.json" or p.startswith(".uaml-local/") or
                any(p.startswith(f".uaml/{name}/") for name in ("backups", "transactions", "proposals", "forks", "supersessions")))]
    record("private_artifacts", not suspected, "PRIVATE_ARTIFACT_TRACKED", "Potential machine-private Registry/artifact paths are tracked; inspect before publishing. Contents were not read.")
    if include_knowledge:
        try:
            _, vault_path, root = authorize(git, registry_path)
            stamp = read_stamp(vault_path)
            notes, issues, complete = scan(root)
            check_read_stamp(vault_path, stamp)
            diagnostics.extend(issues)
            link_issues = relations(notes) if complete else []
            diagnostics.extend(link_issues)
            record("knowledge", complete and not link_issues, "KNOWLEDGE_UNVERIFIED", "Resolve incomplete or inconsistent knowledge before transferring a stable Vault copy.")
        except UamlError as exc:
            diagnostics.append(exc.diagnostic())
            checks.append({"area": "knowledge", "status": "REVIEW"})
    else:
        checks.append({"area": "knowledge", "status": "NOT_REQUESTED"})
    try:
        verify_memory_evidence(git, memory_evidence)
        require_no_pending_checkpoint(git)
        record("memory_evidence", all(path in memory_evidence for path in memory_paths),
               "MEMORY_EVIDENCE_INCOMPLETE", "Migration requires readable, stable evidence for all four managed files.")
    except UamlError as exc:
        record("memory_evidence", False, exc.code, exc.message)
    except OSError:
        record("memory_evidence", False, "CHECKPOINT_MARKER_UNREADABLE", "Cannot inspect the local checkpoint marker.")
    stable_refs = git.references() == baseline and local_upstream_tip() == tracking_tip
    record("git_baseline", stable_refs, "GIT_CHANGED_DURING_CHECK",
           "HEAD, branch or local upstream changed during preflight. Repeat the check on a stable checkout.")
    return {"status": "MIGRATION_CHECKED" if not diagnostics else "MIGRATION_REVIEW_REQUIRED", "mode": mode,
            "project_id": manifest["project"]["id"], **manifest["binding"], "checks": checks, "artifacts": artifacts,
            "git": {**observation, "changes": changes[:30], "change_count": len(changes), "truncated": len(changes) > 30},
            "suspected_private_paths": suspected[:30], "suspected_private_count": len(suspected), "diagnostics": diagnostics,
            "limitations": ["Preflight is local evidence, not completed migration or proof of live remote synchronization.",
                            "No clone, copy, fetch, commit, push, Vault write or automatic approval was performed.",
                            "Transfer the correct Vault separately. On the destination register its new path and explicitly trust the new checkout.",
                            "Private Registry, grants, backups and pending plans are not portable public metadata; knowledge checks require --knowledge and a grant.",
                            "Ignored files, external tools and unsaved conversations are not reconstructed; local-copy users must preserve required files themselves."]}
