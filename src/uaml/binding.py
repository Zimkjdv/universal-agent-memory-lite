from pathlib import Path

from . import registry
from .errors import UamlError
from .formats import digest, frontmatter, now, parse_yaml, project, project_link, read_bytes, text
from .git_state import Git
from .paths import local_key, require_local_registry, unlinked_file
from .storage import lock


def load_project(git: Git):
    raw = read_bytes(unlinked_file(git.root, ".uaml/project.yaml"), "BINDING_MISSING")
    return project(parse_yaml(text(raw))), raw


def link_path(vault_path, vault_data, manifest):
    return unlinked_file(vault_path, f"{vault_data['layout']['projects']}/{manifest['binding']['project_memory_id']}/PROJECT.md")


def verify_vault(value, manifest):
    path = registry.selected(value, manifest["binding"]["vault_id"])
    data, raw = registry.read_vault_snapshot(path)
    if data["vault"]["id"] != manifest["binding"]["vault_id"]:
        raise UamlError("VAULT_ID_MISMATCH", "Selected directory belongs to a different Vault.")
    return path, data, raw


def verify_link(path, data, manifest):
    file = link_path(path, data, manifest)
    header, _ = frontmatter(read_bytes(file, "PROJECT_LINK_MISSING"))
    project_link(header, manifest)
    return file


def trust(git: Git, registry_path: Path, knowledge_access="none"):
    # Serialize approval with identity changes in project fork/checkpoint.
    with lock(unlinked_file(git.root, ".uaml/write.lock")):
        return _trust(git, registry_path, knowledge_access)


def _trust(git: Git, registry_path: Path, knowledge_access="none"):
    if knowledge_access not in ("none", "read", "write"):
        raise UamlError("SCHEMA_INVALID", "Knowledge access must be none, read or write.")
    require_local_registry(registry_path, git.root)
    manifest, raw = load_project(git)
    value = registry.load(registry_path)
    path, data, vault_raw = verify_vault(value, manifest)
    verify_link(path, data, manifest)
    grant = {**git.identity(), "binding_fingerprint": digest(raw),
             "vault_fingerprint": digest(vault_raw),
             "project_id": manifest["project"]["id"], **manifest["binding"],
             "access": "read", "scope": "project_link", "knowledge_access": knowledge_access, "approved_at": now()}

    def change(current):
        # Revalidate the selected candidate and its identity under Registry lock.
        new_path, _, new_raw = verify_vault(current, manifest)
        if local_key(new_path) != local_key(path) or new_raw != vault_raw:
            raise UamlError("WRITE_CONFLICT", "Vault selection or identity bytes changed while approving.")
        current["checkout_grants"] = [g for g in current["checkout_grants"]
                                       if local_key(Path(g["repository_root"])) != local_key(git.root)]
        current["checkout_grants"].append(grant)

    registry.update(registry_path, change)
    return {"status": "TRUSTED", "project_id": manifest["project"]["id"], "access": "read", "scope": "project_link", "knowledge_access": knowledge_access}


def untrust(git: Git, registry_path: Path):
    require_local_registry(registry_path, git.root)
    root = local_key(git.root)

    def other_grants(value):
        return [grant for grant in value["checkout_grants"] if local_key(Path(grant["repository_root"])) != root]

    removed = False

    def revoke(value):
        nonlocal removed
        remaining = other_grants(value)
        removed = len(remaining) != len(value["checkout_grants"])
        if removed:
            value["checkout_grants"] = remaining
        return removed

    current = registry.load(registry_path, allow_missing=True)
    if len(other_grants(current)) != len(current["checkout_grants"]):
        with lock(unlinked_file(git.root, ".uaml/write.lock")):
            registry.update(registry_path, revoke)
    return {"status": "CHECKOUT_GRANT_REVOKED" if removed else "CHECKOUT_GRANT_ABSENT",
            "repository_root": str(git.root)}


def resolve_project(git: Git, registry_path: Path, check_replicas=True):
    """Return the resolution and the project snapshot used to authorize it."""
    manifest, raw = load_project(git)
    result = {"status": "UNRESOLVED", "project": manifest["project"],
              "binding": manifest["binding"], "repository_root": str(git.root),
              "access": {"read": False, "write": "unknown"}, "diagnostics": []}
    try:
        require_local_registry(registry_path, git.root)
        value = registry.load(registry_path)
        identity = git.identity()
        grant = next((g for g in value["checkout_grants"]
                      if local_key(Path(g["repository_root"])) == local_key(git.root)), None)
        expected = {**identity, "binding_fingerprint": digest(raw), "project_id": manifest["project"]["id"], **manifest["binding"]}
        if grant is None or any(grant[key] != val for key, val in expected.items()):
            raise UamlError("CHECKOUT_UNTRUSTED", "Run project trust after reviewing this checkout and binding.")
        path, data, vault_raw = verify_vault(value, manifest)
        if grant["vault_fingerprint"] != digest(vault_raw):
            raise UamlError("CHECKOUT_UNTRUSTED", "Vault layout or identity metadata changed; review and trust again.")
        file = verify_link(path, data, manifest)
        replica_state = None
        if check_replicas:
            from .replicas import guard
            replica_state = guard(manifest, value, grant["vault_fingerprint"])
        # Check containment of repository memory, but keep recovery integrity separate.
        for key in ("project_state", "handoff", "checkpoint"):
            unlinked_file(git.root, manifest["memory"][key])
        result.update(status="RESOLVED", vault_path=str(path), project_link=str(file),
                      vault_fingerprint=grant["vault_fingerprint"], vault_layout=data["layout"],
                      access={"read": True, "write": "unknown", "scope": "project_link", "knowledge_access": grant.get("knowledge_access", "none")})
        if replica_state:
            result["replicas"] = replica_state
    except UamlError as exc:
        result["status"] = exc.code
        result["diagnostics"].append(exc.diagnostic())
    return result, manifest, raw


def resolve(git: Git, registry_path: Path, check_replicas=True):
    return resolve_project(git, registry_path, check_replicas)[0]
