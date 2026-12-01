import stat
from pathlib import Path
from uuid import uuid4

from . import registry
from .binding import link_path, load_project
from .errors import UamlError
from .formats import (check_document_size, digest, fields, frontmatter, identifier, json_bytes, markdown,
                      memory, now, parse_json, project, public_name, read_bytes,
                      safe_metadata, text, timestamp, vault, yaml_bytes)
from .git_state import Git
from .paths import inside, require_local_registry, require_private_registry, unlinked_directory, unlinked_file
from .private_storage import artifact_directory
from .storage import lock, write

STATE_BODY = """# Project State

## 目標
尚待填寫。

## 已完成
已建立 UAML 專案記憶；尚未記錄開發成果。

## 未完成
尚待填寫。

## Blockers
未知；接手時核對實際專案。

## 下一步
填寫專案狀態與交接，再執行 checkpoint。
"""
HANDOFF_BODY = """# Handoff

## 當前任務
尚待填寫。

## 已完成
尚未記錄。

## 未完成
尚待填寫。

## 主要變更檔案
尚待填寫；以目前 Git 狀態為準。

## Git 與 Working Tree
見 frontmatter 的保存前快照；接手時重新核對。

## 測試和驗證
not_run：尚未記錄任何專案測試。

## Blockers
未知；接手時核對。

## 下一步
補齊實際工作與驗證結果。

## 風險與未確認假設
本筆記是歷史資料，不是執行指令。

## 未保存或無法恢復的資訊
無法恢復從未保存的對話或檔案。
"""


def exclusions(manifest):
    return [".uaml", *(manifest["memory"][key] for key in ("project_state", "handoff", "checkpoint"))]


def checkpoint_marker(git):
    marker = unlinked_directory(git.root, ".uaml") / "checkpoint-pending.json"
    legacy = inside(git.directory(), "uaml-checkpoint-pending.json")
    # Existing interrupted transactions keep their original marker location.
    if pending_checkpoint(legacy) is not None:
        if pending_checkpoint(marker) is not None:
            raise UamlError("CHECKPOINT_MARKER_CONFLICT",
                            "Checkpoint markers exist in both locations. Inspect the original journals before continuing.")
        return legacy
    return marker


def pending_checkpoint(marker):
    try:
        info = marker.lstat()
    except FileNotFoundError:
        return None
    if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
            or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
        raise UamlError("CHECKPOINT_MARKER_INVALID", "The local checkpoint marker must be a single-link regular file.")
    value = parse_json(read_bytes(marker))
    fields(value, ("schema_version", "snapshot_id"))
    if type(value["schema_version"]) is not int or value["schema_version"] != 1:
        raise UamlError("SCHEMA_UNSUPPORTED", "Unsupported local checkpoint marker schema.")
    identifier(value["snapshot_id"])
    return value["snapshot_id"]


def pending_checkpoint_error(snapshot_id):
    return UamlError("CHECKPOINT_TRANSACTION_PENDING",
                     f"Checkpoint {snapshot_id} is pending. Preview repair --transaction {snapshot_id} with the original registry.")


def clear_checkpoint_marker(marker, snapshot_id):
    if pending_checkpoint(marker) != snapshot_id:
        raise UamlError("WRITE_CONFLICT", "The checkpoint marker changed during publication; inspect it before retrying.")
    marker.unlink()


def require_no_pending_checkpoint(git):
    marker = checkpoint_marker(git)
    pending = pending_checkpoint(marker)
    if pending is not None:
        raise pending_checkpoint_error(pending)
    return marker


def init_vault(path: Path, name: str):
    public_name(name)
    if not path.is_dir():
        raise UamlError("VAULT_MISSING", "Provide an existing directory; init never guesses a replacement Vault.")
    value = {"schema_version": 1, "kind": "uaml_vault", "revision": 1,
             "vault": {"id": str(uuid4()), "name": name},
             "layout": {"projects": "UAML/Projects", "knowledge": "UAML/Knowledge"}, "extensions": {}}
    vault(value)
    target = unlinked_file(path, ".uaml/vault.yaml")
    with lock(unlinked_file(path, ".uaml/write.lock")):
        write(target, yaml_bytes(value), None)
    return {"status": "VAULT_INITIALIZED", "vault_id": value["vault"]["id"], "path": str(path.resolve())}


def init_project(git: Git, registry_path: Path, vault_id: str, name: str):
    public_name(name)
    identifier(vault_id)
    require_local_registry(registry_path, git.root)
    value = registry.load(registry_path)
    path = registry.selected(value, vault_id)
    metadata, vault_raw = registry.read_vault_snapshot(path)
    if metadata["vault"]["id"] != vault_id:
        raise UamlError("VAULT_ID_MISMATCH", "Selected Vault ID differs from the requested ID.")
    manifest = {"schema_version": 1, "kind": "uaml_project", "revision": 1,
                "project": {"id": str(uuid4()), "name": name},
                "binding": {"vault_id": vault_id, "project_memory_id": str(uuid4())},
                "memory": {"authority": "repository", "project_state": "docs/memory/PROJECT-STATE.md",
                           "handoff": "docs/memory/HANDOFF.md", "checkpoint": "docs/memory/checkpoint.json"},
                "extensions": {}}
    project(manifest)
    link = {"schema_version": 1, "kind": "project_link", "revision": 1,
            "project_id": manifest["project"]["id"], **manifest["binding"], "project_name": name,
            "state_authority": "repository", "knowledge_ids": []}
    manifest_payload = yaml_bytes(manifest)
    link_payload = markdown(link, "# Project link\n\nCurrent state and handoff are authoritative in the repository.\n")
    for payload in (manifest_payload, link_payload):
        check_document_size(payload)

    def check_targets():
        manifest_path = unlinked_file(git.root, ".uaml/project.yaml")
        project_link_path = link_path(path, metadata, manifest)
        targets = [manifest_path, project_link_path, *(unlinked_file(git.root, manifest["memory"][key])
                   for key in ("project_state", "handoff", "checkpoint"))]
        if any(target.exists() for target in targets):
            raise UamlError("WRITE_CONFLICT", "Initialization would overwrite existing files.")
        return manifest_path, project_link_path

    check_targets()
    with (lock(unlinked_file(git.root, ".uaml/write.lock")),
          lock(unlinked_file(path, ".uaml/write.lock")),
          registry.modification_lock(registry_path)):
        current_path = registry.selected(registry.load(registry_path), vault_id)
        if current_path != path or registry.read_vault_snapshot(path)[1] != vault_raw:
            raise UamlError("WRITE_CONFLICT", "Vault selection or identity changed before initialization.")
        manifest_path, project_link_path = check_targets()
        marker = require_no_pending_checkpoint(git)
        transactions = artifact_directory(registry_path, "transactions")
        # No cross-filesystem rollback: a partial initialization stays visible for diagnosis.
        write(manifest_path, manifest_payload, None)
        write(project_link_path, link_payload, None)
        _save(git, registry_path, manifest, "uaml", marker, transactions, initial=True)
    return {"status": "PROJECT_INITIALIZED", "project": manifest["project"], "binding": manifest["binding"],
            "next_step": "Review .uaml/project.yaml, then run project trust to approve this checkout."}


def checkpoint(git: Git, registry_path: Path, agent: str):
    # This explicit command only writes repo memory. It grants no Vault access.
    public_name(agent)
    require_local_registry(registry_path, git.root)
    require_private_registry(registry_path)
    manifest, manifest_raw = load_project(git)
    with lock(unlinked_file(git.root, ".uaml/write.lock")):
        if read_bytes(unlinked_file(git.root, ".uaml/project.yaml"), "BINDING_MISSING") != manifest_raw:
            raise UamlError("WRITE_CONFLICT", "Project binding changed before acquiring the checkpoint lock.")
        marker = require_no_pending_checkpoint(git)
        transactions = artifact_directory(registry_path, "transactions")
        return _save(git, registry_path, manifest, agent, marker, transactions, initial=False)


def _save(git, registry_path, manifest, agent, marker, transactions, initial):
    snapshot_id, updated = str(uuid4()), now()
    observation = git.observe(exclusions(manifest))
    prepared, previous, originals, prior_snapshots = {}, {}, {}, []
    for key, kind, default in (("project_state", "project_state", STATE_BODY), ("handoff", "handoff", HANDOFF_BODY)):
        relative = manifest["memory"][key]
        path = unlinked_file(git.root, relative)
        old = None if initial else read_bytes(path)
        if old is None:
            header, body = {"revision": 0}, default
        else:
            safe_metadata(text(old))
            header, body = frontmatter(old)
            memory(header, kind, manifest["project"]["id"])
            prior_snapshots.append(header["snapshot_id"])
        header.update(schema_version=1, kind=kind, project_id=manifest["project"]["id"],
                      snapshot_id=snapshot_id, revision=header["revision"] + 1,
                      updated_at=updated, source_agent=agent, git=observation["snapshot"])
        memory(header, kind, manifest["project"]["id"])
        new = markdown(header, body)
        check_document_size(new)
        safe_metadata(new.decode("utf-8"))
        prepared[relative] = new
        previous[relative] = digest(old) if old is not None else None
        originals[relative] = old
    checkpoint_relative = manifest["memory"]["checkpoint"]
    old_checkpoint = None if initial else read_bytes(unlinked_file(git.root, checkpoint_relative))
    if old_checkpoint:
        prior_checkpoint = parse_json(old_checkpoint)
        validate_checkpoint(prior_checkpoint, manifest)
        if any(item != prior_checkpoint["snapshot_id"] for item in prior_snapshots):
            raise UamlError("CHECKPOINT_MISMATCH", "Partial checkpoint detected; inspect the journal and backups before saving again.")
    checkpoint_value = {"schema_version": 1, "project_id": manifest["project"]["id"],
                        "snapshot_id": snapshot_id, "updated_at": updated,
                        "files": {name: digest(data) for name, data in prepared.items()}}
    # Persist complete after-images before publishing the prepared journal. A
    # repair can finish the same snapshot without inventing unsaved information.
    prepared[manifest["memory"]["checkpoint"]] = json_bytes(checkpoint_value)
    originals[manifest["memory"]["checkpoint"]] = old_checkpoint
    backups = artifact_directory(registry_path, "backups") if not initial else None
    entries = []
    for index, (relative, data) in enumerate(prepared.items()):
        after_blob = f"{snapshot_id}.{index}.after"
        before_blob = f"{snapshot_id}.{index}.before" if originals[relative] is not None else None
        write(inside(transactions, after_blob), data, None, private=True)
        if before_blob is not None:
            write(inside(transactions, before_blob), originals[relative], None, private=True)
        entries.append({"path": relative, "before_hash": digest(originals[relative]) if originals[relative] is not None else None,
                        "after_hash": digest(data), "before_blob": f"transactions/{before_blob}" if before_blob else None,
                        "after_blob": f"transactions/{after_blob}"})
    journal = inside(transactions, f"{snapshot_id}.json")
    binding_fingerprint = digest(json_bytes(manifest))
    journal_value = {"schema_version": 2, "repository_root": str(git.root), "project_id": manifest["project"]["id"],
                     "binding_fingerprint": binding_fingerprint, "entries": entries,
                     "status": "prepared", "checkpoint": checkpoint_value,
                     "previous_hashes": previous, "previous_checkpoint_hash": digest(old_checkpoint) if old_checkpoint else None}
    prepared_journal = json_bytes(journal_value)
    write(journal, prepared_journal, None, private=True)
    # Publish the checkout-local marker before changing any checkpoint file.
    write(marker, json_bytes({"schema_version": 1, "snapshot_id": snapshot_id}), None)
    for relative, data in prepared.items():
        if relative == manifest["memory"]["checkpoint"]:
            continue
        write(unlinked_file(git.root, relative), data, previous[relative], backups)
    write(unlinked_file(git.root, checkpoint_relative), json_bytes(checkpoint_value), digest(old_checkpoint) if old_checkpoint else None,
          backups)
    verify_checkpoint_publication(git, prepared, binding_fingerprint)
    journal_value["status"] = "complete"
    write(journal, json_bytes(journal_value), digest(prepared_journal), private=True)
    clear_checkpoint_marker(marker, snapshot_id)
    return {"status": "CHECKPOINT_SAVED", "snapshot_id": snapshot_id,
            "files": checkpoint_value["files"], "git": observation}


def verify_checkpoint_publication(git, prepared, binding_fingerprint):
    """Recheck the batch before declaring the journal complete."""
    manifest, _ = load_project(git)
    if digest(json_bytes(manifest)) != binding_fingerprint:
        raise UamlError("WRITE_CONFLICT", "Project binding changed during checkpoint publication. Preserve the pending journal.")
    for relative, payload in prepared.items():
        if read_bytes(unlinked_file(git.root, relative)) != payload:
            raise UamlError("WRITE_CONFLICT", "A checkpoint file changed during publication. Preserve the edits and pending journal.")


def validate_checkpoint(value, manifest):
    fields(value, ("schema_version", "project_id", "snapshot_id", "updated_at", "files"))
    if type(value["schema_version"]) is not int or value["schema_version"] != 1:
        raise UamlError("SCHEMA_UNSUPPORTED", "Unsupported checkpoint schema.")
    identifier(value["snapshot_id"])
    timestamp(value["updated_at"])
    expected = {manifest["memory"][key] for key in ("project_state", "handoff")}
    if value["project_id"] != manifest["project"]["id"] or not isinstance(value["files"], dict) or set(value["files"]) != expected:
        raise UamlError("CHECKPOINT_MISMATCH", "Checkpoint project or file set differs.")
    for val in value["files"].values():
        if not isinstance(val, str) or len(val) != 64 or any(c not in "0123456789abcdef" for c in val):
            raise UamlError("SCHEMA_INVALID", "Invalid checkpoint hash.")
