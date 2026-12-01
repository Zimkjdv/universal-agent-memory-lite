import json
import os
import shutil
import subprocess
import sys
from contextlib import contextmanager
from unittest import skipUnless
from unittest.mock import patch
from uuid import uuid4

from uaml import binding, registry
from uaml.binding import load_project, resolve, trust, untrust
from uaml.errors import UamlError
from uaml.formats import frontmatter, markdown, parse_yaml, yaml_bytes
from uaml.git_state import Git
from uaml.permissions import WindowsAcl
from uaml.project_memory import init_project
from uaml.recovery import recover
from uaml.storage import lock, write

from .support import Workspace
from .test_checkpoint_location import restore_dacls, save_dacls


class BindingTests(Workspace):
    def test_untrust_revokes_only_the_current_checkout_without_opening_vault(self):
        self.bind()
        trust(self.git, self.registry, "write")
        other = self.base / "another checkout"
        shutil.copytree(self.repo, other)
        other_git = Git(other)
        trust(other_git, self.registry, "read")
        with patch("uaml.binding.verify_vault", side_effect=AssertionError("untrust accessed the Vault")):
            self.assertEqual(untrust(self.git, self.registry)["status"], "CHECKOUT_GRANT_REVOKED")
            before_retry = self.registry.read_bytes()
            self.assertEqual(untrust(self.git, self.registry)["status"], "CHECKOUT_GRANT_ABSENT")
        self.assertEqual(self.registry.read_bytes(), before_retry)
        self.assertEqual(resolve(self.git, self.registry)["status"], "CHECKOUT_UNTRUSTED")
        self.assertEqual(resolve(other_git, self.registry)["access"]["knowledge_access"], "read")
        self.assertEqual(len(recover(self.git, self.registry)["sources"]), 2)

    def test_untrust_of_missing_registry_does_not_create_it_or_a_lock_directory(self):
        orphan = self.base / "missing home" / "registry.json"
        self.assertEqual(untrust(self.git, orphan)["status"], "CHECKOUT_GRANT_ABSENT")
        self.assertFalse(orphan.parent.exists())
        self.assertFalse((self.repo / ".uaml").exists())

    def test_end_to_end_and_readonly_resolution(self):
        initialized = self.bind()
        nested_paths = [self.repo / "src" / "模組", self.repo / "docs" / "examples"]
        for directory in nested_paths:
            directory.mkdir(parents=True)
        before = {p: p.read_bytes() for p in self.base.rglob("*") if p.is_file()}
        result = resolve(self.git, self.registry)
        self.assertEqual(result["status"], "RESOLVED")
        self.assertEqual(result["project"], initialized["project"])
        self.assertEqual(result["binding"], initialized["binding"])
        command = [sys.executable, "-m", "uaml", "--registry", str(self.registry), "--json", "resolve"]
        for directory in nested_paths:
            with self.subTest(directory=directory):
                attempts = subprocess.run(command, cwd=directory, stdin=subprocess.DEVNULL,
                                          capture_output=True, check=True, timeout=20)
                self.assertEqual(json.loads(attempts.stdout), result)
                self.assertEqual(attempts.stderr, b"")
        recovered = recover(self.git, self.registry)
        self.assertEqual(recovered["status"], "RECOVERED")
        self.assertTrue(all(s["checkpoint_verified"] for s in recovered["sources"]))
        after = {p: p.read_bytes() for p in self.base.rglob("*") if p.is_file()}
        self.assertEqual(before, after)

    def test_unapproved_checkout_never_reads_vault(self):
        self.bind(approve=False)
        with patch("uaml.binding.verify_vault", side_effect=AssertionError("private Vault read")):
            result = resolve(self.git, self.registry)
        self.assertEqual(result["status"], "CHECKOUT_UNTRUSTED")
        report = recover(self.git, self.registry)
        self.assertEqual(len(report["sources"]), 2)  # Repo memory still available.
        self.assertEqual(report["status"], "DEGRADED")

    def test_copied_fork_requires_new_grant(self):
        self.bind()
        copied = self.base / "fork"
        shutil.copytree(self.repo, copied)
        self.assertEqual(resolve(Git(copied), self.registry)["status"], "CHECKOUT_UNTRUSTED")

    def test_changed_remote_invalidates_grant_without_exposing_url(self):
        self.bind()
        self.git_cmd("remote", "add", "origin", "https://user:secret@example.invalid/project")
        result = resolve(self.git, self.registry)
        self.assertEqual(result["status"], "CHECKOUT_UNTRUSTED")
        self.assertNotIn("secret", str(result))

    def test_checkout_rename_and_remote_change_keep_portable_ids_after_approval(self):
        initialized = self.bind()
        manifest = (self.repo / ".uaml/project.yaml").read_bytes()
        renamed = self.base / "重新命名 checkout"
        self.repo.rename(renamed)
        git = Git(renamed)
        for remote_changes in ((), ("remote", "add", "origin", "https://example.invalid/t16-fixture.git")):
            with self.subTest(remote_changed=bool(remote_changes)):
                if remote_changes:
                    self.git_cmd(*remote_changes, cwd=renamed)
                with patch("uaml.binding.verify_vault", side_effect=AssertionError("unapproved Vault read")):
                    self.assertEqual(resolve(git, self.registry)["status"], "CHECKOUT_UNTRUSTED")
                self.assertEqual(trust(git, self.registry)["status"], "TRUSTED")
                resolved = resolve(git, self.registry)
                self.assertEqual(resolved["status"], "RESOLVED")
                self.assertEqual(resolved["project"], initialized["project"])
                self.assertEqual(resolved["binding"], initialized["binding"])
                self.assertEqual((renamed / ".uaml/project.yaml").read_bytes(), manifest)

    def test_changed_binding_requires_review(self):
        self.bind()
        file = self.repo / ".uaml/project.yaml"
        value = parse_yaml(file.read_text(encoding="utf-8"))
        value["binding"]["project_memory_id"] = str(uuid4())
        file.write_bytes(yaml_bytes(value))
        self.assertEqual(resolve(self.git, self.registry)["status"], "CHECKOUT_UNTRUSTED")

    def test_resolve_checks_the_same_vault_bytes_used_for_layout(self):
        self.bind()
        identity = self.vault / ".uaml/vault.yaml"
        metadata = parse_yaml(identity.read_text(encoding="utf-8"))
        metadata["layout"]["projects"] = "Alternate/Projects"
        actual_read = registry.read_bytes

        def alternate_identity(path, *args):
            return yaml_bytes(metadata) if path == identity else actual_read(path, *args)

        with (patch("uaml.registry.read_bytes", side_effect=alternate_identity),
              patch("uaml.binding.verify_link", side_effect=AssertionError("unapproved project link opened"))):
            self.assertEqual(resolve(self.git, self.registry)["status"], "CHECKOUT_UNTRUSTED")

    def test_trust_rejects_exact_identity_change_after_link_review(self):
        self.bind(approve=False)
        identity = self.vault / ".uaml/vault.yaml"
        before = self.registry.read_bytes()
        verify_link = binding.verify_link

        def edit_metadata(*args):
            link = verify_link(*args)
            identity.write_bytes(identity.read_bytes() + b"\n# Edited during review\n")
            return link

        with patch("uaml.binding.verify_link", side_effect=edit_metadata), self.assertRaises(UamlError) as error:
            trust(self.git, self.registry, "write")
        self.assertEqual(error.exception.code, "WRITE_CONFLICT")
        self.assertEqual(self.registry.read_bytes(), before)

    def test_missing_vault_is_not_created(self):
        self.bind()
        original = self.vault
        self.vault.rename(self.base / "moved")
        self.assertEqual(resolve(self.git, self.registry)["status"], "VAULT_MISSING")
        self.assertFalse(original.exists())

    def test_relocation_preserves_portable_manifest(self):
        initialized = self.bind()
        old_manifest = (self.repo / ".uaml/project.yaml").read_bytes()
        vault_files = {p.relative_to(self.vault): p.read_bytes() for p in self.vault.rglob("*") if p.is_file()}
        original_grants = registry.load(self.registry)["checkout_grants"]
        sources = recover(self.git, self.registry)["sources"]
        moved = self.base / "moved vault"
        self.vault.rename(moved)
        self.assertEqual(resolve(self.git, self.registry)["status"], "VAULT_MISSING")
        command = [sys.executable, "-m", "uaml", "--repo", str(self.repo), "--registry", str(self.registry), "--json"]
        relocated = subprocess.run(command + ["vault", "relocate", self.vault_id, str(moved)],
                                   capture_output=True, check=True, timeout=20)
        self.assertEqual(json.loads(relocated.stdout)["vault_id"], self.vault_id)
        registry_after = registry.load(self.registry)
        self.assertEqual(registry.selected(registry_after, self.vault_id), moved)
        self.assertEqual(registry_after["checkout_grants"], original_grants)
        restored = subprocess.run(command + ["recover"], capture_output=True, check=True, timeout=20)
        result = json.loads(restored.stdout)
        self.assertEqual(result["status"], "RECOVERED")
        self.assertEqual(result["binding"]["binding"], initialized["binding"])
        self.assertEqual(result["binding"]["project"], initialized["project"])
        self.assertEqual(result["sources"], sources)
        self.assertEqual(old_manifest, (self.repo / ".uaml/project.yaml").read_bytes())
        self.assertEqual(vault_files, {p.relative_to(moved): p.read_bytes() for p in moved.rglob("*") if p.is_file()})

    def test_duplicate_registration_and_multiple_copies(self):
        self.bind()
        registry.register(self.registry, self.vault)
        value = registry.load(self.registry)
        self.assertEqual(len(value["vaults"][0]["candidates"]), 1)
        copied = self.base / "copy"
        shutil.copytree(self.vault, copied)
        registry.register(self.registry, copied)
        self.assertEqual(resolve(self.git, self.registry)["status"], "MULTIPLE_CANDIDATES")
        registry.register(self.registry, copied, select=True)
        self.assertEqual(resolve(self.git, self.registry)["status"], "RESOLVED")

    def test_wrong_vault_id_relocation_preserves_registry(self):
        self.bind()
        before = self.registry.read_bytes()
        with self.assertRaises(UamlError):
            registry.register(self.registry, self.vault, expected_id=str(uuid4()), select=True)
        self.assertEqual(before, self.registry.read_bytes())

    def test_cli_vault_registration_and_relocation_in_both_output_modes(self):
        for mode in ("text", "json"):
            with self.subTest(mode=mode):
                registry_path = self.base / mode / "registry.json"
                command = [sys.executable, "-m", "uaml", "--registry", str(registry_path)]
                if mode == "json":
                    command.append("--json")
                command.append("vault")
                replica = self.base / f"副本 {mode}"
                moved = self.base / f"搬遷後 {mode}"
                shutil.copytree(self.vault, replica)

                def check_registration(args, paths, selected_path):
                    result = subprocess.run(command + args, capture_output=True, encoding="utf-8")
                    entry = registry.load(registry_path)["vaults"][0]
                    self.assertEqual({c["path"] for c in entry["candidates"]}, {str(p) for p in paths})
                    selected_id = entry["selected_candidate_id"]
                    selected = next((c["path"] for c in entry["candidates"] if c["candidate_id"] == selected_id), None)
                    self.assertEqual(selected, selected_path)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(result.stderr, "")
                    if mode == "json":
                        self.assertEqual(json.loads(result.stdout), {"status": "VAULT_REGISTERED", **entry})
                    else:
                        self.assertIn("UAML VAULT_REGISTERED", result.stdout)
                        self.assertIn(f"Vault ID: {self.vault_id}", result.stdout)
                        for candidate in entry["candidates"]:
                            marker = " (selected)" if candidate["candidate_id"] == selected_id else ""
                            self.assertIn(f"Vault copy {candidate['candidate_id']}: {candidate['path']}{marker}",
                                          result.stdout.splitlines())
                        self.assertEqual("Selected Vault copy: none" in result.stdout, selected_id is None)

                check_registration(["register", str(self.vault)], [self.vault], str(self.vault))
                check_registration(["register", str(replica)], [self.vault, replica], None)
                replica.rename(moved)
                check_registration(["relocate", self.vault_id, str(moved)], [self.vault, replica, moved], str(moved))

                before = registry_path.read_bytes()
                result = subprocess.run(command + ["relocate", str(uuid4()), str(moved)],
                                        capture_output=True, encoding="utf-8")
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stderr, "")
                if mode == "json":
                    self.assertEqual(json.loads(result.stdout)["status"], "VAULT_ID_MISMATCH")
                else:
                    self.assertIn("[VAULT_ID_MISMATCH]", result.stdout)
                self.assertEqual(registry_path.read_bytes(), before)

    def test_resolve_and_trust_reject_hardlinked_reverse_index_without_reading_it(self):
        self.bind()
        index = next((self.vault / "UAML/Projects").glob("*/PROJECT.md"))
        alias = self.vault / "unrelated.md"
        os.link(index, alias)
        before = alias.read_bytes()
        registry_before = self.registry.read_bytes()
        read = binding.read_bytes

        def guarded_read(path, *args):
            self.assertNotEqual(path, index, "linked project index opened")
            return read(path, *args)

        with patch("uaml.binding.read_bytes", side_effect=guarded_read):
            self.assertEqual(resolve(self.git, self.registry)["status"], "UNSAFE_PATH")
            with self.assertRaises(UamlError) as error:
                trust(self.git, self.registry)
        self.assertEqual(error.exception.code, "UNSAFE_PATH")
        self.assertEqual(alias.read_bytes(), before)
        self.assertEqual(self.registry.read_bytes(), registry_before)

    def test_initialization_does_not_write_through_redirected_projects_directory(self):
        personal = self.vault / "Personal"
        personal.mkdir()
        area = self.vault / "UAML"
        area.mkdir(exist_ok=True)
        self.link_directory(area / "Projects", personal)

        with self.assertRaises(UamlError) as error:
            init_project(self.git, self.registry, self.vault_id, "New project")
        self.assertEqual(error.exception.code, "UNSAFE_PATH")
        self.assertEqual(list(personal.iterdir()), [])
        self.assertFalse((self.repo / ".uaml/project.yaml").exists())

    def test_registered_vault_is_not_followed_after_root_is_redirected(self):
        self.bind()
        moved = self.base / "relocated-vault"
        self.vault.rename(moved)
        self.link_directory(self.vault, moved)
        with patch("uaml.registry.parse_yaml", side_effect=AssertionError("redirected identity opened")):
            self.assertEqual(resolve(self.git, self.registry)["status"], "UNSAFE_PATH")

    def test_vault_identity_hardlink_is_rejected_before_read(self):
        self.bind()
        identity = self.vault / ".uaml/vault.yaml"
        os.link(identity, self.vault / "unrelated.yaml")
        read = registry.read_bytes

        def guard(path, *args):
            self.assertNotEqual(path, identity, "linked Vault identity opened")
            return read(path, *args)

        with patch("uaml.registry.read_bytes", side_effect=guard):
            self.assertEqual(resolve(self.git, self.registry)["status"], "UNSAFE_PATH")

    def test_reverse_link_mismatch_and_missing(self):
        self.bind()
        file = next((self.vault / "UAML/Projects").glob("*/PROJECT.md"))
        header, body = frontmatter(file.read_bytes())
        header["project_id"] = str(uuid4())
        file.write_bytes(markdown(header, body))
        self.assertEqual(resolve(self.git, self.registry)["status"], "PROJECT_LINK_MISMATCH")
        file.unlink()
        self.assertEqual(resolve(self.git, self.registry)["status"], "PROJECT_LINK_MISSING")

    def test_missing_and_corrupt_registry(self):
        self.bind()
        self.registry.unlink()
        self.assertEqual(resolve(self.git, self.registry)["status"], "REGISTRY_MISSING")
        self.registry.write_text("{}", encoding="utf-8")
        self.assertEqual(resolve(self.git, self.registry)["status"], "SCHEMA_INVALID")

    def test_access_denied_is_not_treated_as_empty(self):
        self.bind()
        with patch("uaml.binding.verify_vault", side_effect=UamlError("READ_DENIED", "Denied by fixture")):
            self.assertEqual(resolve(self.git, self.registry)["status"], "READ_DENIED")

    @skipUnless(os.name == "nt", "Windows Vault DACL")
    def test_vault_read_denial_preserves_available_repository_memory(self):
        self.bind()
        identity = self.vault / ".uaml/vault.yaml"
        backend = WindowsAcl()
        permissions = save_dacls(identity, backend)
        before = {p: p.read_bytes() for p in self.base.rglob("*") if p.is_file()}
        try:
            subprocess.run(["icacls", str(identity), "/deny", f"*{backend.current_sid}:(RD)"],
                           capture_output=True, check=True)
            with self.assertRaises(PermissionError):
                identity.read_bytes()
            command = [sys.executable, "-m", "uaml", "--repo", str(self.repo), "--registry", str(self.registry),
                       "--json", "recover"]
            result = subprocess.run(command, capture_output=True, timeout=20)
            self.assertEqual(result.returncode, 1)
            report = json.loads(result.stdout)
            self.assertEqual(report["binding"]["status"], "READ_DENIED")
            self.assertEqual(report["status"], "DEGRADED")
            self.assertEqual(len(report["sources"]), 2)
        finally:
            restore_dacls(permissions, backend)
        self.assertEqual(save_dacls(identity, backend), permissions)
        self.assertEqual(before, {p: p.read_bytes() for p in self.base.rglob("*") if p.is_file()})

    def test_invalid_utf8_vault_degrades_without_hiding_repo_memory(self):
        self.bind()
        (self.vault / ".uaml/vault.yaml").write_bytes(b"\xff")
        result = recover(self.git, self.registry)
        self.assertEqual(result["binding"]["status"], "MEMORY_CORRUPT")
        self.assertEqual(len(result["sources"]), 2)

    def test_malformed_selected_candidate_is_a_diagnostic(self):
        import json
        self.bind()
        value = json.loads(self.registry.read_text(encoding="utf-8"))
        value["vaults"][0]["selected_candidate_id"] = {}
        self.registry.write_text(json.dumps(value), encoding="utf-8")
        self.assertEqual(resolve(self.git, self.registry)["status"], "SCHEMA_INVALID")

    def test_init_rechecks_new_memory_file_before_publishing(self):
        handoff = self.repo / "docs/memory/HANDOFF.md"
        handoff.parent.mkdir(parents=True)
        manual = b"User work created while initialization locks were acquired."

        @contextmanager
        def add_handoff(path):
            with lock(path):
                if path.parent == self.vault / ".uaml":
                    handoff.write_bytes(manual)
                yield

        with patch("uaml.project_memory.lock", side_effect=add_handoff):
            with self.assertRaises(UamlError) as error:
                init_project(self.git, self.registry, self.vault_id, "Conflict test")
        self.assertEqual(error.exception.code, "WRITE_CONFLICT")
        self.assertEqual(handoff.read_bytes(), manual)
        self.assertFalse((self.repo / ".uaml/project.yaml").exists())
        self.assertEqual(list(self.vault.glob("UAML/Projects/*/PROJECT.md")), [])
        self.assertFalse((self.registry.parent / "transactions").exists())

    def test_init_keeps_vault_identity_bytes_stable_before_publishing(self):
        identity = self.vault / ".uaml/vault.yaml"
        modified = identity.read_bytes() + b"\n# Changed while acquiring the Vault lock\n"

        @contextmanager
        def edit_identity(path):
            with lock(path):
                if path.parent == self.vault / ".uaml":
                    identity.write_bytes(modified)
                yield

        with patch("uaml.project_memory.lock", side_effect=edit_identity):
            with self.assertRaises(UamlError) as error:
                init_project(self.git, self.registry, self.vault_id, "Conflict test")
        self.assertEqual(error.exception.code, "WRITE_CONFLICT")
        self.assertEqual(identity.read_bytes(), modified)
        self.assertFalse((self.repo / ".uaml/project.yaml").exists())
        self.assertFalse((self.registry.parent / "transactions").exists())

    def test_init_holds_registry_selection_through_first_checkpoint(self):
        candidate = self.base / "other copy"
        shutil.copytree(self.vault, candidate)
        before = self.registry.read_bytes()
        checked_destinations = []

        def compete_with_init(path, *args, **kwargs):
            if path.name in ("project.yaml", "checkpoint.json"):
                with self.assertRaises(UamlError) as error:
                    registry.register(self.registry, candidate, select=True)
                self.assertEqual(error.exception.code, "WRITE_CONFLICT")
                checked_destinations.append(path.name)
            return write(path, *args, **kwargs)

        with patch("uaml.project_memory.write", side_effect=compete_with_init):
            result = init_project(self.git, self.registry, self.vault_id, "Selection test")
        self.assertEqual(result["status"], "PROJECT_INITIALIZED")
        self.assertEqual(checked_destinations, ["project.yaml", "checkpoint.json"])
        self.assertEqual(self.registry.read_bytes(), before)
        self.assertEqual(list(candidate.glob("UAML/Projects/*/PROJECT.md")), [])
        trust(self.git, self.registry)
        self.assertEqual(recover(self.git, self.registry)["status"], "RECOVERED")

    def test_init_never_overwrites_user_memory_or_agent_rules(self):
        for relative in ("AGENTS.md", "CLAUDE.md", "docs/memory/HANDOFF.md"):
            file = self.repo / relative
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text("user content", encoding="utf-8")
        with self.assertRaises(UamlError) as error:
            init_project(self.git, self.registry, self.vault_id, "Test")
        self.assertEqual(error.exception.code, "WRITE_CONFLICT")
        for relative in ("AGENTS.md", "CLAUDE.md", "docs/memory/HANDOFF.md"):
            self.assertEqual((self.repo / relative).read_text(), "user content")
        self.assertFalse((self.repo / ".uaml/project.yaml").exists())

    def test_registry_inside_repository_rejected(self):
        with self.assertRaises(UamlError) as error:
            init_project(self.git, self.repo / "registry.json", self.vault_id, "Test")
        self.assertEqual(error.exception.code, "REGISTRY_IN_REPOSITORY")

    def test_register_cannot_put_private_registry_in_any_repo_or_vault(self):
        for target in (self.repo / "private.json", self.vault / "private.json"):
            with self.subTest(target=target), self.assertRaises(UamlError) as error:
                registry.register(target, self.vault)
            self.assertIn(error.exception.code, ("REGISTRY_IN_REPOSITORY", "REGISTRY_IN_VAULT"))
            self.assertFalse(target.exists())

    def test_invalid_schema_and_unsafe_paths_fail_before_vault_read(self):
        self.bind()
        manifest, _ = load_project(self.git)
        file = self.repo / ".uaml/project.yaml"
        manifest["schema_version"] = 99
        file.write_bytes(yaml_bytes(manifest))
        with self.assertRaises(UamlError) as error:
            resolve(self.git, self.registry)
        self.assertEqual(error.exception.code, "SCHEMA_UNSUPPORTED")
        manifest["schema_version"] = 1
        manifest["memory"]["handoff"] = ".git/config"
        file.write_bytes(yaml_bytes(manifest))
        with self.assertRaises(UamlError):
            resolve(self.git, self.registry)
