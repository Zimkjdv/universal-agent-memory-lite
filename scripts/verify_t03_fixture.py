"""Verify the synthetic T03 fixture on the destination Windows runner."""
import hashlib
import json
import platform
import subprocess
import sys
from pathlib import Path

repo, vault, registry = (Path(arg).resolve() for arg in sys.argv[1:])
paths = (".uaml/project.yaml", "docs/memory/PROJECT-STATE.md", "docs/memory/HANDOFF.md", "docs/memory/checkpoint.json")


def git(*args):
    return subprocess.check_output(["git", "-C", str(repo), *args])


def uaml(status, *args, repo_scoped=True, expected_exit=0, json_mode=True):
    command = [sys.executable, "-m", "uaml", "--registry", str(registry)]
    if repo_scoped:
        command += ["--repo", str(repo)]
    if json_mode:
        command.append("--json")
    result = subprocess.run(command + list(args), capture_output=True, encoding="utf8")
    assert result.returncode == expected_exit, (status, result.returncode, result.stdout, result.stderr)
    if json_mode:
        value = json.loads(result.stdout)
        assert value["status"] == status, value
        return value
    assert result.stdout.startswith(f"UAML {status}\n") and str(vault) in result.stdout, result.stdout


def digest(data):
    return hashlib.sha256(data).hexdigest()


def tree_bytes(root):
    return {str(p): digest(p.read_bytes()) for p in root.rglob("*") if p.is_file()}


assert not registry.exists()
assert git("config", "--local", "--get", "core.autocrlf").strip() == b"true"
sha = git("rev-parse", "HEAD").decode().strip()
assert sha == git("rev-parse", "@{upstream}").decode().strip()
bytes_by_path = {path: (repo / path).read_bytes() for path in paths}
assert all(content == git("show", f"{sha}:{path}") for path, content in bytes_by_path.items())
checkpoint = json.loads(bytes_by_path["docs/memory/checkpoint.json"])
uaml("REGISTRY_MISSING", "resolve", expected_exit=1)
uaml("VAULT_REGISTERED", "vault", "register", str(vault), repo_scoped=False, json_mode=False)
uaml("CHECKOUT_UNTRUSTED", "resolve", expected_exit=1)
uaml("TRUSTED", "project", "trust")
registry_hash = digest(registry.read_bytes())
vault_before = tree_bytes(vault)
recover = uaml("RECOVERED", "recover", "--compact")
assert recover["binding"]["status"] == "RESOLVED"
assert recover["git"]["snapshot"]["head"] == sha
assert "fixture-t03-next" in json.dumps(recover)
assert len(recover["sources"]) == 2
for source in recover["sources"]:
    assert source["checkpoint_verified"] and source["metadata"]["snapshot_id"] == checkpoint["snapshot_id"]
    assert source["sha256"] == digest(bytes_by_path[source["path"]])
uaml("VALIDATED", "validate")
uaml("MIGRATION_CHECKED", "migration", "check", "--mode", "github")
assert registry_hash == digest(registry.read_bytes()) and vault_before == tree_bytes(vault)
assert not git("status", "--porcelain")
print("T03_EVIDENCE " + json.dumps({
    "git": git("--version").decode().strip(), "python": platform.python_version(),
    "platform": platform.platform(), "python_arch": platform.machine(), "commit": sha,
    "project_id": recover["binding"]["project_id"], **recover["binding"]["identity"],
    "snapshot": checkpoint["snapshot_id"], "sha256": {path: digest(content) for path, content in bytes_by_path.items()},
    "statuses": ["REGISTRY_MISSING", "VAULT_REGISTERED", "CHECKOUT_UNTRUSTED", "TRUSTED",
                 "RECOVERED", "VALIDATED", "MIGRATION_CHECKED"],
}, sort_keys=True))
