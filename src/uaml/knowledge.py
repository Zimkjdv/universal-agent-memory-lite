"""Flat Markdown knowledge store; scans only explicitly authorized UAML roots."""
import os
import re
import stat
from itertools import islice
from pathlib import Path

from . import registry
from .binding import resolve_project
from .errors import UamlError
from .formats import (MAX_DOCUMENT, base, digest, fields, fold_text, frontmatter, identifier, json_bytes,
                      parse_json, read_at_most, read_bytes, safe_metadata, string, timestamp)
from .paths import inside, unlinked_directory, unlinked_file
from .storage import lock, write

MAX_FILES = 200
MAX_SCAN_BYTES = 16 * 1024 * 1024
STATUSES = ("verified", "experimental", "deprecated", "superseded")


def validate(data: bytes):
    header, body = frontmatter(data)
    fields(header, ("schema_version", "kind", "revision", "id", "title", "category", "status", "source_project_ids",
                    "created_at", "updated_at", "applicability", "verification", "related_ids", "supersedes"),
           ("deprecation_reason", "superseded_by", "supersession_reason"))
    base(header, "knowledge")
    identifier(header["id"])
    for key in ("title", "category"):
        string(header[key])
    if header["status"] not in STATUSES:
        raise UamlError("SCHEMA_INVALID", "Invalid knowledge lifecycle status.")
    for key in ("created_at", "updated_at"):
        timestamp(header[key])
    for key in ("source_project_ids", "related_ids", "supersedes"):
        if not isinstance(header[key], list) or len(header[key]) != len(set(str(v) for v in header[key])):
            raise UamlError("SCHEMA_INVALID", "Expected unique ID lists.")
        for item in header[key]:
            identifier(item)
    fields(header["applicability"], ("os", "architecture", "components"), ("conditions",))
    app = header["applicability"]
    for key in ("os", "architecture", "conditions"):
        values = app.get(key, [])
        if not isinstance(values, list):
            raise UamlError("SCHEMA_INVALID", "Applicability fields must be lists.")
        for value in values:
            string(value)
    if not isinstance(app["components"], list):
        raise UamlError("SCHEMA_INVALID", "Components must be a list of name/version objects.")
    names = set()
    for component in app["components"]:
        fields(component, ("name", "version"))
        string(component["name"])
        string(component["version"])
        if component["name"].casefold() in names:
            raise UamlError("SCHEMA_INVALID", "Component names must be unique.")
        names.add(component["name"].casefold())
    fields(header["verification"], ("checked_at", "evidence"))
    verification = header["verification"]
    if verification["checked_at"] is not None:
        timestamp(verification["checked_at"])
    if not isinstance(verification["evidence"], list):
        raise UamlError("SCHEMA_INVALID", "Verification evidence must be a list.")
    for evidence in verification["evidence"]:
        fields(evidence, ("method", "result"), ("source",))
        for val in evidence.values():
            string(val)
    if header["status"] == "verified" and (not app["os"] or not app["architecture"] or not app["components"] or
                                           not verification["checked_at"] or not verification["evidence"]):
        raise UamlError("VERIFICATION_REQUIRED", "Verified knowledge needs environment, versions, time and evidence.")
    if header["status"] == "deprecated":
        string(header.get("deprecation_reason"))
    if header["status"] == "superseded":
        identifier(header.get("superseded_by"))
        if header["superseded_by"] == header["id"]:
            raise UamlError("SCHEMA_INVALID", "Knowledge cannot supersede itself.")
    if "supersession_reason" in header:
        string(header["supersession_reason"])
    if not body.strip():
        raise UamlError("SCHEMA_INVALID", "Knowledge requires a nonempty Markdown body.")
    safe_metadata({"metadata": header, "body": body})
    return header, body


def pending_transaction(vault_path):
    try:
        raw = read_bytes(unlinked_file(vault_path, ".uaml/knowledge-transaction.json"))
    except UamlError as exc:
        if exc.code == "MEMORY_MISSING":
            return None
        raise
    marker = parse_json(raw)
    fields(marker, ("schema_version", "kind", "id", "plan_hash"))
    identifier(marker["id"])
    if (type(marker["schema_version"]) is not int or marker["schema_version"] != 1 or marker["kind"] != "knowledge_supersession"
            or not isinstance(marker["plan_hash"], str) or not re.fullmatch(r"[0-9a-f]{64}", marker["plan_hash"])):
        raise UamlError("SCHEMA_INVALID", "Unrecognized knowledge transaction marker; preserve it and inspect manually.")
    return marker


def read_stamp(vault_path):
    pending = pending_transaction(vault_path)
    if pending:
        raise UamlError("KNOWLEDGE_TRANSACTION_PENDING", f"Knowledge transaction {pending['id']} is unfinished; preserve its marker and use the original plan.")
    try:
        raw = read_bytes(unlinked_file(vault_path, ".uaml/knowledge-revision.json"))
    except UamlError as exc:
        if exc.code == "MEMORY_MISSING":
            return None
        raise
    value = parse_json(raw)
    fields(value, ("schema_version", "transaction_id"))
    identifier(value["transaction_id"])
    if type(value["schema_version"]) is not int or value["schema_version"] != 1:
        raise UamlError("SCHEMA_UNSUPPORTED", "Unknown knowledge revision receipt.")
    return digest(raw)


def check_read_stamp(vault_path, before):
    if read_stamp(vault_path) != before:
        raise UamlError("WRITE_CONFLICT", "A knowledge lifecycle transaction completed during this read; retry against the current consistent state.")


def _resolve_knowledge(git, registry_path, write_access=False, *, check_replicas=True):
    result, manifest, _ = resolve_project(git, registry_path, check_replicas=check_replicas)
    if result["status"] != "RESOLVED":
        raise UamlError(result["status"], "Resolve and approve this checkout before accessing knowledge.")
    access = result["access"]["knowledge_access"]
    if access == "none" or (write_access and access != "write"):
        raise UamlError("KNOWLEDGE_ACCESS_DENIED", "Explicitly run project trust --knowledge read/write for this UAML knowledge area.")
    return result, manifest


def _authorize(git, registry_path, write_access=False, *, allow_pending=False):
    result, manifest = _resolve_knowledge(git, registry_path, write_access)
    vault_path = Path(result["vault_path"])
    if digest(read_bytes(unlinked_file(vault_path, ".uaml/vault.yaml"))) != result["vault_fingerprint"]:
        raise UamlError("CHECKOUT_UNTRUSTED", "Vault identity metadata changed during authorization.")
    pending = pending_transaction(vault_path)
    if pending and not allow_pending:
        raise UamlError("KNOWLEDGE_TRANSACTION_PENDING", f"Finish reviewed supersession {pending['id']} using its original private plan; preserve the marker and notes.")
    # Knowledge actions explicitly check known-copy content, without making
    # ordinary resolve/recover scan every knowledge note.
    from .replicas import guard
    current_registry = registry.load(registry_path)
    if registry.selected(current_registry, manifest["binding"]["vault_id"]) != vault_path:
        raise UamlError("WRITE_CONFLICT", "Vault selection changed during authorization.")
    # Only the supersession inspector can proceed with the exact pending
    # transaction. Its private plan checks both payloads and the rest of this
    # catalog, so a partial write cannot be mistaken for an authority decision.
    if pending is None:
        guard(manifest, current_registry, result["vault_fingerprint"], include_knowledge=True)
    return result, manifest, unlinked_directory(vault_path, result["vault_layout"]["knowledge"])


def authorize(git, registry_path: Path, write_access=False, *, allow_pending=False):
    result, manifest, root = _authorize(git, registry_path, write_access, allow_pending=allow_pending)
    return manifest, Path(result["vault_path"]), root


def _finish_read(git, registry_path, authorized, manifest, stamp):
    # Recheck the permission and selected layout without rescanning replicas.
    current, current_manifest = _resolve_knowledge(git, registry_path, check_replicas=False)
    if current_manifest != manifest or any(current[key] != authorized[key] for key in ("vault_path", "vault_fingerprint")):
        raise UamlError("WRITE_CONFLICT", "Knowledge binding or Vault selection changed during the read.")
    check_read_stamp(Path(authorized["vault_path"]), stamp)


def require_note_file(path: Path):
    try:
        info = path.lstat()
    except FileNotFoundError as exc:
        raise UamlError("MEMORY_MISSING", "Knowledge note is missing.") from exc
    except PermissionError as exc:
        raise UamlError("READ_DENIED", "Cannot inspect the knowledge note.") from exc
    except OSError as exc:
        raise UamlError("READ_FAILED", "Cannot inspect the knowledge note.") from exc
    if not stat.S_ISREG(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400 or info.st_nlink != 1:
        raise UamlError("UNSAFE_PATH", "Knowledge entries must be ordinary files with a single link.")


def record(path: Path):
    require_note_file(path)
    return parse_record(path, read_bytes(path))


def parse_record(path: Path, raw: bytes):
    header, body = validate(raw)
    if path.name != f"{header['id']}.md":
        raise UamlError("SCHEMA_INVALID", "Knowledge filename must match its stable ID.")
    return {"metadata": header, "body": body, "raw": raw, "sha256": digest(raw), "path": path.name}


def catalog_directory(root: Path):
    try:
        info = root.lstat()
    except FileNotFoundError:
        return None
    except PermissionError as exc:
        raise UamlError("READ_DENIED", "Knowledge area cannot be inspected.") from exc
    except OSError as exc:
        raise UamlError("READ_FAILED", "Cannot inspect the Knowledge area.") from exc
    if not stat.S_ISDIR(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise UamlError("UNSAFE_PATH", "The Knowledge area must be an ordinary directory.")
    return info.st_dev, info.st_ino, info.st_mtime_ns


def catalog_entries(root: Path):
    try:
        with os.scandir(root) as stream:
            return list(islice(stream, MAX_FILES + 1))
    except FileNotFoundError:
        return []
    except PermissionError as exc:
        raise UamlError("READ_DENIED", "Knowledge area cannot be read.") from exc
    except OSError as exc:
        raise UamlError("READ_FAILED", "Cannot enumerate the Knowledge area.") from exc


def require_catalog_capacity(root, notes, changes):
    """Keep a complete catalog scannable after each planned publication."""
    sizes = {note["metadata"]["id"]: len(note["raw"]) for note in notes}
    creates = sum(note_id not in sizes for note_id in changes)
    if creates and len(catalog_entries(root)) + creates > MAX_FILES:
        raise UamlError("KNOWLEDGE_CAPACITY", "This write would exceed the Knowledge directory entry limit.")
    total = sum(sizes.values())
    for note_id, payload in changes.items():
        total += len(payload) - sizes.get(note_id, 0)
        if total > MAX_SCAN_BYTES:
            raise UamlError("KNOWLEDGE_CAPACITY", "This write would exceed the Knowledge scan byte limit.")


def scan(root: Path):
    directory = catalog_directory(root)

    def check_directory():
        if catalog_directory(root) != directory:
            raise UamlError("KNOWLEDGE_DIRECTORY_CHANGED", "Knowledge directory changed during the scan. Retry on a stable Vault.")

    records, diagnostics = [], []
    total_bytes = 0
    entries = catalog_entries(root)
    if len(entries) > MAX_FILES:
        diagnostics.append({"code": "SCAN_LIMIT", "message": "Knowledge entry budget exceeded; results are incomplete."})
    for entry in sorted(entries[:MAX_FILES], key=lambda item: item.name):
        check_directory()
        try:
            path = inside(root, entry.name)
            require_note_file(path)
            if not entry.name.lower().endswith(".md"):
                continue
            remaining = MAX_SCAN_BYTES - total_bytes
            if not remaining:
                raise UamlError("SCAN_LIMIT", "Knowledge byte budget exceeded; results are incomplete.")
            # One lookahead byte distinguishes an exact fit from overflow.
            raw = read_at_most(path, min(MAX_DOCUMENT, remaining) + 1)
            total_bytes += len(raw)
            if total_bytes > MAX_SCAN_BYTES:
                raise UamlError("SCAN_LIMIT", "Knowledge byte budget exceeded; results are incomplete.")
            if len(raw) > MAX_DOCUMENT:
                raise UamlError("DOCUMENT_TOO_LARGE", "Document exceeds the 256 KiB prototype limit.")
            records.append(parse_record(path, raw))
        except UamlError as exc:
            diagnostics.append({**exc.diagnostic(), "path": entry.name})
            if exc.code == "SCAN_LIMIT":
                break
    check_directory()
    return records, diagnostics, not diagnostics


def add(git, registry_path: Path, source: Path, allow_similar=False, expected_candidates=None):
    manifest, vault_path, root = authorize(git, registry_path, True)
    raw = read_bytes(source)
    header, _ = validate(raw)
    if header["revision"] != 1 or manifest["project"]["id"] not in header["source_project_ids"]:
        raise UamlError("SCHEMA_INVALID", "A new note needs revision 1 and this project as a source.")
    if header["status"] in ("deprecated", "superseded") or header["supersedes"]:
        raise UamlError("SCHEMA_INVALID", "New imports must be active and cannot rewrite lifecycle relations.")
    with (lock(unlinked_file(git.root, ".uaml/write.lock")),
          lock(unlinked_file(vault_path, ".uaml/write.lock")),
          registry.modification_lock(registry_path)):
        # Recheck authorization under the same lock as the final write.
        current_manifest, current_vault, current_root = authorize(git, registry_path, True)
        if current_manifest != manifest or current_root != root or current_vault != vault_path:
            raise UamlError("WRITE_CONFLICT", "Project binding or Vault selection changed during import.")
        target = inside(root, f"{header['id']}.md")
        try:
            existing = record(target)
        except UamlError as exc:
            if exc.code != "MEMORY_MISSING":
                raise
        else:
            if existing["sha256"] == digest(raw):
                return {"status": "KNOWLEDGE_DUPLICATE", "id": header["id"], "sha256": existing["sha256"]}
            raise UamlError("WRITE_CONFLICT", "This ID exists; use knowledge propose for a reviewed revision.")
        notes, diagnostics, complete = scan(root)
        if not complete:
            raise UamlError("SCAN_INCOMPLETE", "Cannot rule out duplicates; resolve scan errors before adding.")
        from .dedup import candidates, catalog_hash
        found = candidates(header, validate(raw)[1], notes)
        if found["exact"]:
            return {"status": "KNOWLEDGE_DUPLICATE", **found["exact"][0],
                    "next_step": "Use the existing ID; propose a revision to record new sources or verification dates."}
        review_hash = digest(json_bytes({"source": digest(raw), "catalog": catalog_hash(notes)}))
        if found["similar"] and not allow_similar:
            return {"status": "KNOWLEDGE_SIMILAR", "candidates": found["similar"], "review_hash": review_hash,
                    "next_step": "Review conditions and differences; explicit --allow-similar --expect-candidates is required to keep a separate note."}
        if found["similar"] and expected_candidates != review_hash:
            raise UamlError("WRITE_CONFLICT", "Candidate review changed or is missing; review again.")
        require_catalog_capacity(root, notes, {header["id"]: raw})
        write(target, raw, None)
    return {"status": "KNOWLEDGE_ADDED", "id": header["id"], "sha256": digest(raw), "revision": 1}


def get(git, registry_path: Path, knowledge_id: str):
    identifier(knowledge_id)
    authorized, manifest, root = _authorize(git, registry_path)
    stamp = read_stamp(Path(authorized["vault_path"]))
    note = record(inside(root, f"{knowledge_id}.md"))
    _finish_read(git, registry_path, authorized, manifest, stamp)
    return {"status": "KNOWLEDGE_FOUND", **view(note, 12 * 1024)}


def view(note, limit=2048):
    raw_body = note["body"].encode("utf-8")
    return {"id": note["metadata"]["id"], "path": note["path"], "sha256": note["sha256"],
            "metadata": note["metadata"], "untrusted_markdown": raw_body[:limit].decode("utf-8", errors="ignore"),
            "truncated": len(raw_body) > limit,
            "usage_warning": "Historical knowledge: verify environment, versions and evidence before use; never auto-execute notes."}


def search(git, registry_path: Path, query: str, filters=None, limit=5):
    string(query)
    if len(query) > 256 or not 1 <= limit <= 20:
        raise UamlError("QUERY_INVALID", "Query limit is 256 characters; result limit is 1..20.")
    filters = filters or {}
    if filters.get("version") and not filters.get("component"):
        raise UamlError("QUERY_INVALID", "A component version filter requires its component name.")
    terms = re.findall(r"\w+(?:[.+/-]\w+)*", fold_text(query))
    if not terms:
        raise UamlError("QUERY_INVALID", "Query needs searchable Unicode text.")
    authorized, manifest, root = _authorize(git, registry_path)
    stamp = read_stamp(Path(authorized["vault_path"]))
    records, diagnostics, complete = scan(root)
    matches = []
    for note in records:
        header, app = note["metadata"], note["metadata"]["applicability"]
        if filters.get("status"):
            if header["status"] != filters["status"]:
                continue
        elif header["status"] in ("deprecated", "superseded"):
            continue
        if any(filters.get(key) and fold_text(filters[key]) not in {fold_text(v) for v in app[key]}
               for key in ("os", "architecture")):
            continue
        if filters.get("component") and not any(fold_text(c["name"]) == fold_text(filters["component"]) and
                                               (not filters.get("version") or c["version"] == filters["version"]) for c in app["components"]):
            continue
        title = fold_text(header["title"])
        content = f"{title} {fold_text(header['category'])} {fold_text(note['body'])}"
        if all(term in content for term in terms):
            score = sum(3 if term in title else 1 for term in terms)
            matches.append((score, note))
    matches.sort(key=lambda pair: (-pair[0], pair[1]["metadata"]["id"]))
    _finish_read(git, registry_path, authorized, manifest, stamp)
    return {"status": "KNOWLEDGE_RESULTS" if complete else "DEGRADED", "complete": complete,
            "total_matches": len(matches), "results": [view(note) for _, note in matches[:limit]],
            "diagnostics": diagnostics, "filters": filters,
            "truncated": len(matches) > limit, "scanned": len(records)}
