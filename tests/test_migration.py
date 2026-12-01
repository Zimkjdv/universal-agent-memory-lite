import json
import shutil
import subprocess
import sys
from unittest.mock import patch
from uuid import uuid4

from uaml import migration, registry
from uaml.binding import load_project, trust
from uaml.errors import UamlError
from uaml.formats import digest, frontmatter, json_bytes, markdown
from uaml.git_state import Git
from uaml.project_memory import checkpoint, checkpoint_marker
from uaml.recovery import recover, recover_snapshot

from .support import Workspace


class MigrationTests(Workspace):
    def setUp(self):
        super().setUp()
        self.bind()

    def install_rules(self):
        plan = migration.rules(self.git)
        return migration.rules(self.git, True, plan["plan_hash"])

    def committed_source(self):
        self.install_rules()
        self.git_cmd("add", ".")
        self.git_cmd("commit", "-m", "track byte-preserving rules and memory")
        checkpoint(self.git, self.registry, "codex")
        self.git_cmd("add", "docs/memory")
        self.git_cmd("commit", "-m", "save clean checkpoint")
        remote = self.base / "origin.git"
        self.git_cmd("init", "--bare", str(remote))
        self.git_cmd("remote", "add", "origin", str(remote))
        self.git_cmd("push", "-u", "origin", "main")
        # Remote identity changed, so approval is explicit again.
        trust(self.git, self.registry)
        return remote

    def test_local_preflight_is_readonly_and_accepts_saved_uncommitted_work(self):
        (self.repo / "app.py").write_text("saved local work\n", encoding="utf-8")
        checkpoint(self.git, self.registry, "codex")
        before = {p: p.read_bytes() for p in self.base.rglob("*") if p.is_file()}
        report = migration.check(self.git, self.registry, "local")
        self.assertEqual(report["status"], "MIGRATION_CHECKED", report["diagnostics"])
        self.assertEqual(before, {p: p.read_bytes() for p in self.base.rglob("*") if p.is_file()})
        self.assertFalse(all(a["present_in_head"] for a in report["artifacts"]))

    def test_github_preflight_rejects_unsaved_or_uncommitted_memory(self):
        report = migration.check(self.git, self.registry, "github")
        codes = {d["code"] for d in report["diagnostics"]}
        self.assertIn("MEMORY_NOT_COMMITTED_EXACTLY", codes)
        self.assertIn("BYTE_RULES_UNVERIFIED", codes)
        self.assertIn("WORKTREE_NOT_IN_CLONE", codes)

    def test_committed_memory_only_head_change_is_explained(self):
        self.committed_source()
        recovery = recover(self.git, self.registry)
        self.assertEqual(recovery["status"], "RECOVERED")
        self.assertTrue(all(s["head_evidence"]["status"] == "MEMORY_ONLY" for s in recovery["sources"]))
        report = migration.check(self.git, self.registry, "github")
        self.assertEqual(report["status"], "MIGRATION_CHECKED", report["diagnostics"])
        self.assertTrue(all(a["same_as_head"] for a in report["artifacts"]))

    def test_preflight_keeps_commit_evidence_pinned_if_head_moves(self):
        self.committed_source()
        original_head = self.git_cmd("rev-parse", "HEAD").decode().strip()

        def save_new_commit(*args, **kwargs):
            report = recover_snapshot(*args, **kwargs)
            self.git_cmd("rm", "docs/memory/.gitattributes")
            self.git_cmd("commit", "-m", "change rule during preflight")
            return report

        with patch("uaml.migration.recover_snapshot", side_effect=save_new_commit):
            report = migration.check(self.git, self.registry, "github")
        self.assertEqual(report["status"], "MIGRATION_REVIEW_REQUIRED")
        self.assertEqual(report["git"]["snapshot"]["head"], original_head)
        checks = {item["area"]: item["status"] for item in report["checks"]}
        self.assertEqual(checks["docs/memory/.gitattributes_rules"], "PASS")
        self.assertEqual(checks["local_tracking_ref"], "PASS")
        self.assertEqual(checks["git_baseline"], "REVIEW")
        self.assertIn("GIT_CHANGED_DURING_CHECK", {d["code"] for d in report["diagnostics"]})

    def test_preflight_refuses_branch_switch_at_same_commit(self):
        self.committed_source()

        def switch_checkout(*args, **kwargs):
            report = recover_snapshot(*args, **kwargs)
            self.git_cmd("switch", "-c", "another-branch")
            return report

        with patch("uaml.migration.recover_snapshot", side_effect=switch_checkout):
            report = migration.check(self.git, self.registry, "local")
        self.assertEqual(report["status"], "MIGRATION_REVIEW_REQUIRED")
        self.assertEqual({d["code"] for d in report["diagnostics"]}, {"GIT_CHANGED_DURING_CHECK"})

    def test_preflight_refuses_local_tracking_tip_moved_during_check(self):
        self.committed_source()
        pending_checkpoints = migration.pending_checkpoints

        def move_tracking_ref(*args):
            result = pending_checkpoints(*args)
            earlier = self.git_cmd("rev-parse", "HEAD^").decode().strip()
            self.git_cmd("update-ref", "refs/remotes/origin/main", earlier)
            return result

        with patch("uaml.migration.pending_checkpoints", side_effect=move_tracking_ref):
            report = migration.check(self.git, self.registry, "github")
        self.assertEqual(report["status"], "MIGRATION_REVIEW_REQUIRED")
        self.assertEqual({d["code"] for d in report["diagnostics"]}, {"GIT_CHANGED_DURING_CHECK"})

    def test_preflight_does_not_mix_recovered_content_with_later_file_hashes(self):
        relative = "docs/memory/HANDOFF.md"
        handoff = self.repo / relative
        original = handoff.read_bytes()
        modified = original + b"\nManual edit after recovery.\n"

        def edit_after_recovery(*args, **kwargs):
            report = recover_snapshot(*args, **kwargs)
            handoff.write_bytes(modified)
            return report

        with patch("uaml.migration.recover_snapshot", side_effect=edit_after_recovery):
            report = migration.check(self.git, self.registry, "local")
        self.assertEqual(report["status"], "MIGRATION_REVIEW_REQUIRED")
        self.assertIn("MEMORY_CHANGED_DURING_READ", {d["code"] for d in report["diagnostics"]})
        artifacts = {item["path"]: item["sha256"] for item in report["artifacts"]}
        self.assertEqual(artifacts[relative], digest(original))
        self.assertEqual(handoff.read_bytes(), modified)

    def test_checkpoint_pending_after_recovery_requires_review_even_if_files_match(self):
        pending_checkpoints = migration.pending_checkpoints
        marker = checkpoint_marker(self.git)
        value = json_bytes({"schema_version": 1, "snapshot_id": str(uuid4())})

        def publish_pending(*args):
            result = pending_checkpoints(*args)
            marker.write_bytes(value)
            return result

        with patch("uaml.migration.pending_checkpoints", side_effect=publish_pending):
            report = migration.check(self.git, self.registry, "local")
        self.assertEqual(report["status"], "MIGRATION_REVIEW_REQUIRED")
        self.assertIn("CHECKPOINT_TRANSACTION_PENDING", {d["code"] for d in report["diagnostics"]})
        self.assertEqual(marker.read_bytes(), value)

    def test_real_clone_with_crlf_and_fresh_registry_preserves_binding_and_hashes(self):
        remote = self.committed_source()
        destination = self.base / "new-computer" / "clone"
        self.git_cmd("clone", "--config", "core.autocrlf=true", "--branch", "main", str(remote), str(destination))
        self.assertEqual(self.git_cmd("config", "--local", "--get", "core.autocrlf", cwd=destination).strip(), b"true")
        new_vault = self.base / "new-computer" / "different-drive-vault"
        shutil.copytree(self.vault, new_vault)
        new_registry = self.base / "new-computer" / "private" / "registry.json"
        new_git = Git(destination)
        initial = recover(new_git, new_registry)
        self.assertEqual(initial["binding"]["status"], "REGISTRY_MISSING")
        registry.register(new_registry, new_vault)
        self.assertEqual(recover(new_git, new_registry)["binding"]["status"], "CHECKOUT_UNTRUSTED")
        trust(new_git, new_registry)
        result = migration.check(new_git, new_registry, "github")
        self.assertEqual(result["status"], "MIGRATION_CHECKED", result["diagnostics"])
        self.assertTrue(all(s["checkpoint_verified"] for s in recover(new_git, new_registry)["sources"]))
        self.assertEqual(load_project(self.git)[0]["binding"], load_project(new_git)[0]["binding"])
        for relative in [".uaml/project.yaml", "docs/memory/PROJECT-STATE.md", "docs/memory/HANDOFF.md", "docs/memory/checkpoint.json"]:
            self.assertEqual((self.repo / relative).read_bytes(), (destination / relative).read_bytes())

    def test_local_copy_keeps_staged_unstaged_and_untracked_files(self):
        self.committed_source()
        (self.repo / "local-only.txt").write_text("committed locally\n", encoding="utf-8")
        self.git_cmd("add", "local-only.txt")
        self.git_cmd("commit", "-m", "keep a local-only commit")
        head = self.git_cmd("rev-parse", "HEAD")
        self.assertEqual(self.git_cmd("rev-list", "--count", "@{upstream}..HEAD").strip(), b"1")
        (self.repo / "app.py").write_text("staged\n", encoding="utf-8")
        self.git_cmd("add", "app.py")
        (self.repo / "app.py").write_text("unstaged\n", encoding="utf-8")
        (self.repo / "新工作.txt").write_text("untracked", encoding="utf-8")
        saved = checkpoint(self.git, self.registry, "manual")
        status = self.git_cmd("status", "--porcelain=v1", "-z")
        destination = self.base / "copied-project"
        new_vault = self.base / "copied-vault"
        shutil.copytree(self.repo, destination)
        shutil.copytree(self.vault, new_vault)
        new_registry = self.base / "other-private" / "registry.json"
        registry.register(new_registry, new_vault)
        new_git = Git(destination)
        trust(new_git, new_registry)

        def hashes():
            return {path: digest(path.read_bytes()) for path in self.base.rglob("*") if path.is_file()}

        before = hashes()
        result = migration.check(new_git, new_registry, "local")
        self.assertEqual(result["status"], "MIGRATION_CHECKED", result["diagnostics"])
        command = [sys.executable, "-m", "uaml", "--repo", str(destination), "--registry", str(new_registry),
                   "--json", "recover"]
        restored = json.loads(subprocess.run(command, capture_output=True, check=True).stdout)
        self.assertEqual(restored["status"], "RECOVERED")
        self.assertEqual(restored["git"]["snapshot"]["head"], head.decode("ascii").strip())
        self.assertEqual(restored["git"]["remote_freshness"], "unknown")
        changes = {item["path"]: item["status"] for item in restored["git"]["changes"]}
        self.assertEqual(changes["app.py"], "MM")
        self.assertEqual(changes["新工作.txt"], "??")
        self.assertEqual({source["metadata"]["snapshot_id"] for source in restored["sources"]}, {saved["snapshot_id"]})
        # Check UAML's reads before git status can refresh the copied index.
        self.assertEqual(before, hashes())
        self.assertEqual(self.git_cmd("rev-list", "--count", "@{upstream}..HEAD", cwd=destination).strip(), b"1")
        self.assertEqual(status, self.git_cmd("status", "--porcelain=v1", "-z", cwd=destination))
        self.assertEqual(self.git_cmd("show", ":app.py"), self.git_cmd("show", ":app.py", cwd=destination))
        self.assertEqual((destination / "新工作.txt").read_text(encoding="utf-8"), "untracked")

    def test_rules_preview_apply_preserve_existing_attributes_and_index(self):
        root_rules = self.repo / ".gitattributes"
        root_rules.write_text("*.py text\n", encoding="utf-8")
        prior = self.git_cmd("ls-files", "--stage", "-z")
        plan = migration.rules(self.git)
        self.assertFalse((self.repo / ".uaml/.gitattributes").exists())
        self.install_rules()
        self.assertEqual(root_rules.read_text(encoding="utf-8"), "*.py text\n")
        self.assertEqual(prior, self.git_cmd("ls-files", "--stage", "-z"))
        self.assertEqual(migration.rules(self.git, True, plan["plan_hash"])["status"], "MIGRATION_RULES_INSTALLED")

    def test_existing_different_rule_and_stale_plan_refuse_overwrite(self):
        plan = migration.rules(self.git)
        path = self.repo / "docs/memory/.gitattributes"
        path.write_text("*.md text eol=lf\n", encoding="utf-8")
        self.assertEqual(migration.rules(self.git)["status"], "MIGRATION_RULE_CONFLICT")
        with self.assertRaises(UamlError):
            migration.rules(self.git, True, plan["plan_hash"])
        self.assertEqual(path.read_text(encoding="utf-8"), "*.md text eol=lf\n")
        self.assertFalse((self.repo / ".uaml/.gitattributes").exists())

    def test_changed_code_or_snapshot_integrity_requires_review(self):
        self.committed_source()
        (self.repo / "app.py").write_text("not saved in handoff\n", encoding="utf-8")
        report = migration.check(self.git, self.registry, "local")
        self.assertIn("STALE_MEMORY", {d["code"] for d in report["diagnostics"]})
        file = self.repo / "docs/memory/HANDOFF.md"
        file.write_bytes(file.read_bytes() + b"\nmanual pending memory\n")
        report = migration.check(self.git, self.registry, "local")
        self.assertIn("MEMORY_INCOMPLETE", {d["code"] for d in report["diagnostics"]})

    def test_pending_checkpoint_and_tracked_private_registry_are_reported(self):
        journal = next((self.registry.parent / "transactions").glob("*.json"))
        value = json.loads(journal.read_bytes())
        value["status"] = "prepared"
        journal.write_bytes(json_bytes(value))
        (self.repo / "registry.json").write_text("{}", encoding="utf-8")
        self.git_cmd("add", "registry.json")
        report = migration.check(self.git, self.registry, "local")
        codes = {d["code"] for d in report["diagnostics"]}
        self.assertIn("CHECKPOINT_TRANSACTION_PENDING", codes)
        self.assertIn("PRIVATE_ARTIFACT_TRACKED", codes)

    def test_knowledge_is_opt_in_and_requires_existing_grant(self):
        with patch("uaml.migration.scan", side_effect=AssertionError("implicit knowledge scan")):
            migration.check(self.git, self.registry, "local")
        report = migration.check(self.git, self.registry, "local", True)
        self.assertIn("KNOWLEDGE_ACCESS_DENIED", {d["code"] for d in report["diagnostics"]})
        trust(self.git, self.registry, "read")
        self.assertEqual(migration.check(self.git, self.registry, "local", True)["status"], "MIGRATION_CHECKED")

    def test_linked_worktree_copy_requires_external_git_metadata(self):
        self.committed_source()
        destination = self.base / "linked-checkout"
        self.git_cmd("worktree", "add", "-b", "migration-test", str(destination))
        new_git = Git(destination)
        trust(new_git, self.registry)
        report = migration.check(new_git, self.registry, "local")
        self.assertIn("EXTERNAL_GIT_DIRECTORY", {d["code"] for d in report["diagnostics"]})

    def test_preflight_requires_a_full_unique_checkout_attribute_inventory(self):
        self.committed_source()
        original_run = self.git.run

        def omit_all(raw):
            return b""

        def truncate_value(raw):
            return raw[:-2]

        def duplicate_path_attribute(raw):
            fields = raw.removesuffix(b"\0").split(b"\0")
            return b"\0".join([*fields[:3], *fields[:3], *fields[6:], b""])

        for change in (omit_all, truncate_value, duplicate_path_attribute):
            def altered(*args, **kwargs):
                raw = original_run(*args, **kwargs)
                return change(raw) if args[0] == "check-attr" else raw

            with self.subTest(change=change.__name__), patch.object(self.git, "run", side_effect=altered):
                report = migration.check(self.git, self.registry, "github")
                self.assertEqual(report["status"], "MIGRATION_REVIEW_REQUIRED")
                self.assertIn({"area": "checkout_attributes", "status": "REVIEW"}, report["checks"])
                self.assertIn("CHECKOUT_ATTRIBUTES_UNVERIFIED", {d["code"] for d in report["diagnostics"]})

    def test_local_attribute_override_cannot_silently_reenable_transform(self):
        self.committed_source()
        (self.repo / ".git/info/attributes").write_text(".uaml/project.yaml text eol=crlf\n", encoding="utf-8")
        report = migration.check(self.git, self.registry, "github")
        self.assertIn("CHECKOUT_TRANSFORM", {d["code"] for d in report["diagnostics"]})

    def test_changed_destination_newline_config_is_reported_as_dirty(self):
        remote = self.committed_source()
        destination = self.base / "newline-config-changed"
        self.git_cmd("clone", "--config", "core.autocrlf=true", "--branch", "main", str(remote), str(destination))
        self.git_cmd("config", "--local", "core.autocrlf", "false", cwd=destination)
        new_git = Git(destination)
        trust(new_git, self.registry)
        report = migration.check(new_git, self.registry, "github")
        self.assertEqual(report["status"], "MIGRATION_REVIEW_REQUIRED")
        self.assertIn("WORKTREE_NOT_IN_CLONE", {d["code"] for d in report["diagnostics"]})

    def test_pending_vault_knowledge_transaction_requires_original_plan(self):
        trust(self.git, self.registry, "read")
        marker = {"schema_version": 1, "kind": "knowledge_supersession", "id": str(uuid4()), "plan_hash": "0" * 64}
        (self.vault / ".uaml/knowledge-transaction.json").write_bytes(json_bytes(marker))
        report = migration.check(self.git, self.registry, "local", True)
        self.assertIn("KNOWLEDGE_TRANSACTION_PENDING", {d["code"] for d in report["diagnostics"]})

    def test_malformed_private_journal_degrades_without_traceback(self):
        journal = next((self.registry.parent / "transactions").glob("*.json"))
        value = json.loads(journal.read_bytes())
        value["repository_root"] = 123
        journal.write_bytes(json_bytes(value))
        report = migration.check(self.git, self.registry, "local")
        self.assertIn("JOURNAL_INVALID", {d["code"] for d in report["diagnostics"]})

    def test_cli_rules_and_source_check(self):
        command = [sys.executable, "-m", "uaml", "--repo", str(self.repo), "--registry", str(self.registry), "--json", "migration"]
        preview = subprocess.run(command + ["rules"], capture_output=True, check=True)
        plan = json.loads(preview.stdout)
        applied = subprocess.run(command + ["rules", "--apply", "--expect-plan", plan["plan_hash"]], capture_output=True, check=True)
        self.assertEqual(json.loads(applied.stdout)["status"], "MIGRATION_RULES_INSTALLED")
        result = subprocess.run(command + ["check", "--mode", "github"], capture_output=True)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)["status"], "MIGRATION_REVIEW_REQUIRED")
