import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from uaml.errors import UamlError
from uaml.formats import MAX_DOCUMENT, digest, read_bytes
from uaml.git_state import Git
from uaml.storage import lock, read_replace_target, write

from .support import Workspace


class GitTests(Workspace):
    def test_subdirectory_and_worktree_root(self):
        folder = self.repo / "nested"
        folder.mkdir()
        self.assertEqual(Git(folder).root, self.repo.resolve())
        worktree = self.base / "other worktree"
        self.git_cmd("worktree", "add", "-b", "other", str(worktree))
        self.assertEqual(Git(worktree).root, worktree.resolve())
        self.assertTrue((worktree / ".git").is_file())

    def test_unborn_and_detached_head(self):
        empty = self.base / "unborn"
        empty.mkdir()
        self.git_cmd("init", "-b", "main", cwd=empty)
        state = Git(empty).observe()["snapshot"]
        self.assertIsNone(state["head"])
        self.assertEqual(state["branch"], "main")
        self.git_cmd("checkout", "--detach")
        self.assertIsNone(self.git.observe()["snapshot"]["branch"])

    def test_staged_rename_keeps_both_paths(self):
        self.git_cmd("mv", "app.py", "renamed.py")
        changes = self.git.observe()["changes"]
        self.assertEqual(changes[0]["path"], "renamed.py")
        self.assertEqual(changes[0]["original_path"], "app.py")

    @unittest.skipIf(os.name == "nt", "POSIX path with trailing whitespace")
    def test_repository_root_keeps_trailing_space(self):
        folder = self.base / "trailing "
        folder.mkdir()
        self.git_cmd("init", "-b", "main", cwd=folder)
        git = Git(folder)
        self.assertEqual(git.root, folder.resolve())
        self.assertEqual(git.directory(), (folder / ".git").resolve())

    def test_invalid_utf8_rename_is_only_displayed(self):
        run = self.git.run

        def status_with_invalid_path(*args, **kwargs):
            if args[0] == "status":
                return b"R  renamed.txt\0old-\xff.txt\0"
            return run(*args, **kwargs)

        with (patch.object(self.git, "run", side_effect=status_with_invalid_path),
              patch.object(self.git, "staged_evidence", side_effect=AssertionError("queried lossy paths")),
              patch.object(Path, "open", side_effect=AssertionError("opened lossy paths"))):
            report = self.git.observe(excluded=("renamed.txt", "old-\ufffd.txt"))
        self.assertEqual(report["snapshot"]["working_tree"], "dirty")
        self.assertIsNone(report["snapshot"]["working_tree_fingerprint"])
        self.assertIn("UTF-8", report["fingerprint_warning"])
        self.assertEqual(report["changes"], [
            {"status": "R ", "path": "renamed.txt", "original_path": "old-\ufffd.txt"},
        ])

    def test_batched_index_queries_preserve_the_original_fingerprint(self):
        names = [f"{index:02} staged 中文 {index}.txt" for index in range(15)]
        for name in names:
            (self.repo / name).write_bytes(name.encode("utf-8"))
        self.git_cmd("add", "--", *names[::2])
        (self.repo / "app.py").write_bytes(b"unstaged change")
        expected = self.git.observe()
        with (patch("uaml.git_state.MAX_STAGE_ARGUMENT_UNITS", 100),
              patch.object(self.git, "run", wraps=self.git.run) as invoke):
            actual = self.git.observe()
        calls = [call for call in invoke.call_args_list if call.args[0] == "ls-files"]
        self.assertGreater(len(calls), 1)
        self.assertIsNotNone(expected["snapshot"]["working_tree_fingerprint"])
        self.assertEqual(actual, expected)

    @unittest.skipUnless(os.name == "nt", "Windows command-line length")
    def test_large_real_windows_status_can_be_fingerprinted(self):
        for index in range(300):
            path = self.repo / f"{index:03} 資料 {'x' * 110}.txt"
            path.write_bytes(b"fixture")
        self.git_cmd("add", "--all")
        report = self.git.observe()
        self.assertEqual(len(report["changes"]), 300)
        self.assertIsNotNone(report["snapshot"]["working_tree_fingerprint"])
        self.assertIsNone(report["fingerprint_warning"])

    @unittest.skipUnless(os.name == "nt", "Windows long-path support")
    def test_long_unicode_windows_path_is_fingerprinted(self):
        import winreg

        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\FileSystem") as key:
                enabled, _ = winreg.QueryValueEx(key, "LongPathsEnabled")
        except FileNotFoundError:
            enabled = 0
        if not enabled:
            self.skipTest("Windows long paths are not enabled on this host")
        self.git_cmd("config", "--local", "core.longpaths", "true")
        relative = Path(*("長路徑 " + "x" * 75 for _ in range(4)), "中文 notes.txt")
        path = self.repo / relative
        self.assertGreater(len(str(path)), 260)
        path.parent.mkdir(parents=True)
        path.write_bytes(b"first")
        self.git_cmd("add", relative.as_posix())
        first = self.git.observe()
        self.assertEqual(first["changes"][0]["path"], relative.as_posix())
        self.assertIsNone(first["fingerprint_warning"])
        path.write_bytes(b"revised")
        second = self.git.observe()
        self.assertIsNone(second["fingerprint_warning"])
        self.assertNotEqual(first["snapshot"]["working_tree_fingerprint"], second["snapshot"]["working_tree_fingerprint"])

    def test_over_budget_change_count_retains_status_without_opening_files(self):
        for name in ("a.txt", "b.txt"):
            (self.repo / name).write_bytes(b"fixture")
        with (patch("uaml.git_state.MAX_FINGERPRINT_PATHS", 1),
              patch.object(Path, "open", side_effect=AssertionError("over-budget content read"))):
            report = self.git.observe()
        self.assertEqual(len(report["changes"]), 2)
        self.assertEqual(report["snapshot"]["working_tree"], "dirty")
        self.assertIsNone(report["snapshot"]["working_tree_fingerprint"])
        self.assertIsNotNone(report["fingerprint_warning"])

    def test_git_observation_rejects_branch_switch_at_the_same_commit(self):
        run = self.git.run
        original = self.git_cmd("rev-parse", "HEAD")
        switched = False

        def switch_during_status(*args, **kwargs):
            nonlocal switched
            result = run(*args, **kwargs)
            if args[0] == "status" and not switched:
                self.git_cmd("switch", "-c", "different-branch")
                switched = True
            return result

        with patch.object(self.git, "run", side_effect=switch_during_status):
            with self.assertRaises(UamlError) as error:
                self.git.observe()
        self.assertEqual(error.exception.code, "GIT_CHANGED_DURING_OBSERVATION")
        self.assertEqual(self.git_cmd("rev-parse", "HEAD"), original)
        self.assertEqual(self.git.observe()["snapshot"]["branch"], "different-branch")

    def test_git_observation_refuses_status_changed_at_the_same_commit(self):
        path = self.repo / "late-change.txt"
        observe_status = self.git.worktree_status

        def create_after_first_status():
            raw = observe_status()
            if not path.exists():
                path.write_bytes(b"new work")
            return raw

        with patch.object(self.git, "worktree_status", side_effect=create_after_first_status):
            with self.assertRaises(UamlError) as error:
                self.git.observe()
        self.assertEqual(error.exception.code, "GIT_CHANGED_DURING_OBSERVATION")
        self.assertIn("Worktree or index status changed", error.exception.message)
        self.assertIn({"status": "??", "path": "late-change.txt"}, self.git.observe()["changes"])

    def test_environment_files_are_not_fingerprinted(self):
        (self.repo / ".env").write_text("PRIVATE=value")
        result = self.git.observe()
        self.assertIsNone(result["snapshot"]["working_tree_fingerprint"])
        self.assertIsNotNone(result["fingerprint_warning"])
        self.assertNotIn("PRIVATE=value", str(result))

    def test_hardlinked_changes_are_reported_without_reading_content(self):
        source = self.base / "outside-worktree.txt"
        source.write_bytes(b"synthetic unrelated data")
        path = self.repo / "linked.txt"
        os.link(source, path)
        with patch.object(Path, "open", side_effect=AssertionError("linked content read")):
            report = self.git.observe()
        self.assertIn({"path": "linked.txt", "status": "??"}, report["changes"])
        self.assertEqual(report["snapshot"]["working_tree"], "dirty")
        self.assertIsNone(report["snapshot"]["working_tree_fingerprint"])
        self.assertIsNotNone(report["fingerprint_warning"])

    @unittest.skipUnless(hasattr(os, "mkfifo"), "POSIX named pipes")
    def test_named_pipe_change_is_not_opened(self):
        path = self.repo / "changed.txt"
        path.write_bytes(b"synthetic fixture")
        git_run = self.git.run

        def replace_after_status(*args, **kwargs):
            result = git_run(*args, **kwargs)
            if args[0] == "status":
                path.unlink()
                os.mkfifo(path)
            return result

        with (patch.object(self.git, "run", side_effect=replace_after_status),
              patch.object(Path, "open", side_effect=AssertionError("would block on FIFO"))):
            report = self.git.observe()
        self.assertIn({"path": "changed.txt", "status": "??"}, report["changes"])
        self.assertIsNone(report["snapshot"]["working_tree_fingerprint"])
        self.assertIsNotNone(report["fingerprint_warning"])

    def test_swapped_worktree_file_is_not_read_for_fingerprint(self):
        path = self.repo / "changed.txt"
        retired = self.base / "retired.txt"
        path.write_bytes(b"original")
        open_file = Path.open
        opened = []

        def open_after_swap(target, *args, **kwargs):
            if target == path:
                path.rename(retired)
                with open_file(path, "wb") as replacement:
                    replacement.write(b"different file")
                stream = open_file(path, *args, **kwargs)
                stream.read = lambda *args: self.fail("replacement content was read")
                opened.append(target)
                return stream
            return open_file(target, *args, **kwargs)

        with patch.object(Path, "open", open_after_swap):
            report = self.git.observe()
        self.assertEqual(opened, [path])
        self.assertEqual(report["snapshot"]["working_tree"], "dirty")
        self.assertIsNone(report["snapshot"]["working_tree_fingerprint"])
        self.assertIn("replaced or modified", report["fingerprint_warning"])

    def test_content_modified_during_read_produces_no_fingerprint(self):
        path = self.repo / "changed.txt"
        path.write_bytes(b"original")
        open_file = Path.open

        def open_for_change(target, *args, **kwargs):
            stream = open_file(target, *args, **kwargs)
            if target == path:
                read = stream.read

                def read_then_change(size):
                    content = read(size)
                    with open_file(path, "ab") as modification:
                        modification.write(b" changed")
                    return content

                stream.read = read_then_change
            return stream

        with patch.object(Path, "open", open_for_change):
            report = self.git.observe()
        self.assertEqual(path.read_bytes(), b"original changed")
        self.assertIsNone(report["snapshot"]["working_tree_fingerprint"])
        self.assertIn("replaced or modified", report["fingerprint_warning"])

    def test_worktree_content_uses_only_remaining_budget_plus_one_byte(self):
        for name in ("a.txt", "b.txt"):
            (self.repo / name).write_bytes(b"abc")
        with patch("uaml.git_state.MAX_WORKTREE_BYTES", 6):
            self.assertIsNotNone(self.git.observe()["snapshot"]["working_tree_fingerprint"])

        requests = []
        original_open = Path.open

        def observed_open(path, *args, **kwargs):
            stream = original_open(path, *args, **kwargs)
            original_read = stream.read

            def observed_read(size=-1):
                requests.append(size)
                return original_read(size)

            stream.read = observed_read
            return stream

        with (patch("uaml.git_state.MAX_WORKTREE_BYTES", 4),
              patch("uaml.git_state.MAX_WORKTREE_FILE_BYTES", 3),
              patch.object(Path, "open", observed_open)):
            report = self.git.observe()
        self.assertEqual(requests, [4, 2])
        self.assertIsNone(report["snapshot"]["working_tree_fingerprint"])
        self.assertIn("budget", report["fingerprint_warning"])


class StorageTests(Workspace):
    def test_conflicting_write_keeps_user_content(self):
        target = self.base / "note.md"
        write(target, b"first", None)
        target.write_bytes(b"manual edit")
        with self.assertRaises(UamlError) as error:
            write(target, b"replacement", digest(b"first"))
        self.assertEqual(error.exception.code, "WRITE_CONFLICT")
        self.assertEqual(target.read_bytes(), b"manual edit")
        with self.assertRaises(UamlError):
            write(target, b"create again", None)

    def test_create_rejects_existing_destination_without_opening_it(self):
        target = self.base / "existing.md"
        target.write_bytes(b"user data")
        backups = self.base / "unused backups"
        with patch("uaml.storage.read_at_most", side_effect=AssertionError("existing target opened")):
            with self.assertRaises(UamlError) as caught:
                write(target, b"ignored", None, backups)
        self.assertEqual(caught.exception.code, "WRITE_CONFLICT")
        self.assertEqual(target.read_bytes(), b"user data")
        self.assertFalse(backups.exists())

    def test_create_race_preserves_file_that_appeared_during_publication(self):
        target = self.base / "racing.md"
        create_link = os.link

        def competing_write(temporary, destination):
            destination.write_bytes(b"competing work")
            create_link(temporary, destination)

        with patch("uaml.storage.os.link", side_effect=competing_write):
            with self.assertRaises(UamlError) as caught:
                write(target, b"new document", None)
        self.assertEqual(caught.exception.code, "WRITE_CONFLICT")
        self.assertEqual(target.read_bytes(), b"competing work")
        self.assertEqual(list(self.base.glob(".uaml-*.tmp")), [])

    def test_replace_refuses_hardlinked_target_before_opening(self):
        target = self.base / "target.md"
        unrelated = self.base / "other.md"
        unrelated.write_bytes(b"saved bytes")
        os.link(unrelated, target)
        with patch("uaml.storage.read_at_most", side_effect=AssertionError("linked target opened")):
            with self.assertRaises(UamlError) as error:
                write(target, b"new bytes", digest(b"saved bytes"))
        self.assertEqual(error.exception.code, "UNSAFE_PATH")
        self.assertTrue(target.samefile(unrelated))
        self.assertEqual(unrelated.read_bytes(), b"saved bytes")

    def test_replace_does_not_read_a_file_swapped_during_open(self):
        import builtins

        target = self.base / "target.md"
        retired = self.base / "retired.md"
        payload = b"identical text"
        target.write_bytes(payload)
        backups = self.base / "backups"
        opened = builtins.open

        def open_after_swap(path, *args, **kwargs):
            self.assertEqual(path, target)
            target.rename(retired)
            with opened(target, "wb") as replacement:
                replacement.write(payload)
            stream = opened(path, *args, **kwargs)
            stream.read = lambda *args: self.fail("replacement bytes read")
            return stream

        with patch("uaml.formats.open", side_effect=open_after_swap, create=True) as handler:
            with self.assertRaises(UamlError) as error:
                write(target, b"new bytes", digest(payload), backups)
        handler.assert_called_once()
        self.assertEqual(error.exception.code, "WRITE_CONFLICT")
        self.assertEqual(target.read_bytes(), payload)
        self.assertEqual(retired.read_bytes(), payload)
        self.assertFalse(backups.exists())

    def test_replace_preserves_a_new_file_even_with_the_same_bytes(self):
        target = self.base / "target.md"
        retired = self.base / "original.md"
        target.write_bytes(b"same bytes")
        fsync = os.fsync

        def swap_after_staging(fd):
            fsync(fd)
            target.rename(retired)
            target.write_bytes(b"same bytes")

        with patch("uaml.storage.os.fsync", side_effect=swap_after_staging):
            with self.assertRaises(UamlError) as error:
                write(target, b"new bytes", digest(b"same bytes"))
        self.assertEqual(error.exception.code, "WRITE_CONFLICT")
        self.assertEqual(target.read_bytes(), retired.read_bytes())
        self.assertFalse(target.samefile(retired))
        self.assertEqual(list(self.base.glob(".uaml-*.tmp")), [])

    def test_replace_rejects_a_swapped_stage_without_removing_it(self):
        target = self.base / "target.md"
        retired = self.base / "retired-stage.md"
        target.write_bytes(b"original")
        swapped = []

        def swap_staged_file(path, expected, original=None):
            if path == target and original is not None:
                temporary = next(self.base.glob(".uaml-*.tmp"))
                temporary.rename(retired)
                temporary.write_bytes(b"intended")
                swapped.append(temporary)
            return read_replace_target(path, expected, original)

        with patch("uaml.storage.read_replace_target", side_effect=swap_staged_file):
            with self.assertRaises(UamlError) as error:
                write(target, b"intended", digest(b"original"))
        self.assertEqual(error.exception.code, "WRITE_CONFLICT")
        self.assertEqual(target.read_bytes(), b"original")
        self.assertEqual(swapped[0].read_bytes(), retired.read_bytes())
        self.assertFalse(swapped[0].samefile(retired))

    def test_create_rejects_a_stage_with_unexpected_bytes(self):
        target = self.base / "target.md"

        def alter_staged_contents(path, expected, original=None):
            path.write_bytes(b"changed!")
            return read_replace_target(path, expected, original)

        with patch("uaml.storage.read_replace_target", side_effect=alter_staged_contents):
            with self.assertRaises(UamlError) as error:
                write(target, b"intended", None)
        self.assertEqual(error.exception.code, "WRITE_CONFLICT")
        self.assertFalse(target.exists())
        self.assertEqual(list(self.base.glob(".uaml-*.tmp")), [])

    def test_rewrite_has_original_backup(self):
        target = self.base / "note.md"
        backups = self.base / "backups"
        write(target, b"first", None)
        write(target, b"second", digest(b"first"), backups)
        self.assertEqual(target.read_bytes(), b"second")
        self.assertEqual([p.read_bytes() for p in backups.iterdir()], [b"first"])

    def test_oversize_create_does_not_publish_or_create_parent(self):
        target = self.base / "new-parent" / "note.md"
        with self.assertRaises(UamlError) as caught:
            write(target, b"x" * (MAX_DOCUMENT + 1), None)
        self.assertEqual(caught.exception.code, "DOCUMENT_TOO_LARGE")
        self.assertFalse(target.parent.exists())

    def test_oversize_update_keeps_original_and_creates_no_backup(self):
        target = self.base / "note.md"
        target.write_bytes(b"original")
        backups = self.base / "size-backups"
        with self.assertRaises(UamlError) as caught:
            write(target, b"x" * (MAX_DOCUMENT + 1), digest(b"original"), backups)
        self.assertEqual(caught.exception.code, "DOCUMENT_TOO_LARGE")
        self.assertEqual(target.read_bytes(), b"original")
        self.assertFalse(backups.exists())
        self.assertEqual(list(self.base.glob(".uaml-*.tmp")), [])

    def test_exact_byte_limit_remains_readable_for_unicode_content(self):
        target = self.base / "exact.md"
        data = "中".encode() * (MAX_DOCUMENT // 3) + b"x" * (MAX_DOCUMENT % 3)
        self.assertEqual(len(data), MAX_DOCUMENT)
        write(target, data, None)
        self.assertEqual(read_bytes(target), data)

    def test_lock_publishes_complete_owner_record(self):
        path = self.base / "writer.lock"
        original_link = os.link

        def publish(source, target):
            self.assertEqual(target, path)
            self.assertFalse(path.exists())
            owner = json.loads(source.read_bytes())
            self.assertEqual(owner["pid"], os.getpid())
            self.assertTrue(owner["owner"])
            self.assertTrue(owner["created_at"])
            original_link(source, target)

        with patch("uaml.storage.os.link", side_effect=publish) as link:
            with lock(path):
                self.assertEqual(list(self.base.glob(".uaml-lock-*.tmp")), [])
                self.assertEqual(path.stat().st_nlink, 1)
        link.assert_called_once()
        self.assertFalse(path.exists())

    def test_failed_lock_preparation_leaves_no_lock(self):
        path = self.base / "writer.lock"
        with patch("uaml.storage.os.fsync", side_effect=OSError("sync failed")):
            with self.assertRaisesRegex(OSError, "sync failed"):
                with lock(path):
                    self.fail("acquired an unpublished lock")
        self.assertFalse(path.exists())
        self.assertEqual(list(self.base.glob(".uaml-lock-*.tmp")), [])

    def test_live_process_lock_is_not_stolen(self):
        path = self.base / "writer.lock"
        code = "import sys,time; from pathlib import Path; from uaml.storage import lock;\nwith lock(Path(sys.argv[1])):\n print('locked', flush=True)\n time.sleep(30)\n"
        process = subprocess.Popen([sys.executable, "-c", code, str(path)], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            self.assertEqual(process.stdout.readline().strip(), b"locked")
            payload = path.read_bytes()
            with self.assertRaises(UamlError) as error:
                with lock(path):
                    self.fail("stole the lock")
            self.assertEqual(error.exception.code, "WRITE_CONFLICT")
            self.assertEqual(payload, path.read_bytes())
        finally:
            process.terminate()
            process.communicate(timeout=5)

    def test_replacement_lock_with_copied_token_is_not_opened_or_removed(self):
        path = self.base / "owner.lock"
        moved = self.base / "retired.lock"
        with patch.object(Path, "open", autospec=True, side_effect=Path.open) as opened:
            with lock(path):
                path.rename(moved)
                path.write_bytes(moved.read_bytes())
                opened.reset_mock()
            opened.assert_not_called()
        self.assertEqual(path.read_bytes(), moved.read_bytes())
        self.assertFalse(path.samefile(moved))

    def test_linked_lock_is_not_opened_during_cleanup(self):
        path = self.base / "owner.lock"
        alias = self.base / "alias.lock"
        with patch.object(Path, "open", autospec=True, side_effect=Path.open) as opened:
            with lock(path):
                os.link(path, alias)
                opened.reset_mock()
            opened.assert_not_called()
        self.assertTrue(path.samefile(alias))

    def test_replaced_lock_is_not_removed(self):
        path = self.base / "writer.lock"
        with lock(path):
            path.write_bytes(b"different owner")
        self.assertEqual(path.read_bytes(), b"different owner")


class CliTests(Workspace):
    def cli(self, *args):
        process = subprocess.run([sys.executable, "-m", "uaml", "--json", "--repo", str(self.repo),
                                  "--registry", str(self.registry), *args], capture_output=True)
        return process, json.loads(process.stdout.decode("utf-8"))

    def test_json_success_and_error_exit_codes(self):
        self.bind()
        process, result = self.cli("recover")
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertEqual(result["status"], "RECOVERED")
        self.registry.unlink()
        process, result = self.cli("resolve")
        self.assertEqual(process.returncode, 1)
        self.assertEqual(result["status"], "REGISTRY_MISSING")

    def test_actual_cli_init_register_trust_save_recover(self):
        process, result = self.cli("project", "init", "--vault", self.vault_id, "--name", "CLI 專案")
        self.assertEqual(process.returncode, 0, result)
        process, result = self.cli("project", "trust")
        self.assertEqual(process.returncode, 0, result)
        process, result = self.cli("checkpoint", "--agent", "claude-code")
        self.assertEqual(process.returncode, 0, result)
        process, result = self.cli("recover")
        self.assertEqual(process.returncode, 0, result)
        self.assertEqual(result["sources"][0]["metadata"]["source_agent"], "claude-code")

    @unittest.skipUnless(os.name == "nt", "Windows sharing modes")
    def test_checkpoint_reports_file_in_use_and_can_repair_after_handle_closes(self):
        self.bind()
        target = self.repo / "docs/memory/HANDOFF.md"
        original = target.read_bytes()
        # A normal Windows reader allows reads but prevents replacing the file.
        with target.open("rb"):
            process, result = self.cli("checkpoint", "--agent", "codex")
            self.assertEqual(process.returncode, 1, result)
            self.assertEqual(result["status"], "FILE_IN_USE", result)
            self.assertEqual(target.read_bytes(), original)
        _, report = self.cli("recover")
        self.assertEqual(report["status"], "DEGRADED")
        transaction = next(item["message"].split()[1] for item in report["diagnostics"]
                           if item["code"] == "CHECKPOINT_TRANSACTION_PENDING")
        _, plan = self.cli("repair", "--transaction", transaction)
        process, result = self.cli("repair", "--transaction", transaction, "--apply", "--expect-plan", plan["plan_hash"])
        self.assertEqual(process.returncode, 0, result)
        self.assertEqual(result["status"], "REPAIRED")
        self.assertEqual(self.cli("recover")[1]["status"], "RECOVERED")

    @unittest.skipUnless(os.name == "nt", "Windows read-only file attribute")
    def test_checkpoint_reports_write_denied_for_read_only_file(self):
        self.bind()
        target = self.repo / "docs/memory/HANDOFF.md"
        original = target.read_bytes()
        target.chmod(0o444)
        try:
            process, result = self.cli("checkpoint")
            self.assertEqual(process.returncode, 1, result)
            self.assertEqual(result["status"], "WRITE_DENIED", result)
            self.assertEqual(target.read_bytes(), original)
        finally:
            target.chmod(0o644)

    @unittest.skipUnless(os.name == "nt", "Windows exclusive handle")
    def test_recover_reports_locked_note_and_preserves_available_source(self):
        self.bind()
        target = self.repo / "docs/memory/HANDOFF.md"
        import ctypes
        from ctypes import wintypes

        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        create = kernel.CreateFileW
        create.argtypes = (wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p,
                           wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE)
        create.restype = wintypes.HANDLE
        close = kernel.CloseHandle
        close.argtypes, close.restype = (wintypes.HANDLE,), wintypes.BOOL
        handle = create(str(target), 0x80000000, 0, None, 3, 0, None)  # GENERIC_READ, no sharing, OPEN_EXISTING
        self.assertNotEqual(handle, ctypes.c_void_p(-1).value, ctypes.get_last_error())
        try:
            result, report = self.cli("recover")
            self.assertEqual(result.returncode, 1, report)
            self.assertEqual(report["status"], "DEGRADED")
            self.assertIn("FILE_IN_USE", {item["code"] for item in report["diagnostics"]})
            self.assertEqual([source["path"] for source in report["sources"]], ["docs/memory/PROJECT-STATE.md"])
        finally:
            close(handle)

    def test_cli_project_untrust_is_idempotent(self):
        self.bind()
        for expected in ("CHECKOUT_GRANT_REVOKED", "CHECKOUT_GRANT_ABSENT"):
            result, data = self.cli("project", "untrust")
            self.assertEqual(result.returncode, 0, data)
            self.assertEqual(data["status"], expected)
        self.assertEqual(self.cli("resolve")[1]["status"], "CHECKOUT_UNTRUSTED")

    def test_cli_missing_vault_register_does_not_create_directory(self):
        absent = self.base / "absent"
        process, result = self.cli("vault", "register", str(absent))
        self.assertEqual(process.returncode, 1)
        self.assertEqual(result["status"], "VAULT_MISSING")
        self.assertFalse(absent.exists())
