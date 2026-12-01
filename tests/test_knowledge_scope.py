import os
import shutil
from uuid import uuid4
from unittest.mock import patch

from uaml import binding, registry, replicas
from uaml.errors import UamlError
from uaml.knowledge import add, authorize, catalog_entries, get, parse_record, record, scan, search
from uaml.formats import markdown, read_at_most, yaml_bytes

from .test_knowledge import KnowledgeWorkspace


class KnowledgeScopeTests(KnowledgeWorkspace):
    def test_linked_knowledge_root_is_rejected_before_content_read_or_write(self):
        private = self.vault / "Personal"
        private.mkdir()
        header, body = self.note()
        note = private / f"{header['id']}.md"
        note.write_bytes(markdown(header, body))
        root = self.vault / "UAML/Knowledge"
        self.link_directory(root, private)
        source = self.source(header, body)
        original = note.read_bytes()

        def guarded_read(path, *args):
            self.assertFalse(path.resolve().is_relative_to(private), "private note read")
            return read_at_most(path, *args)

        for operation in (lambda: search(self.git, self.registry, "Python"),
                          lambda: get(self.git, self.registry, header["id"]),
                          lambda: add(self.git, self.registry, source)):
            with self.subTest(operation=operation):
                with (patch("uaml.knowledge.read_at_most", side_effect=guarded_read),
                      patch("uaml.formats.read_at_most", side_effect=guarded_read)):
                    with self.assertRaises(UamlError) as error:
                        operation()
                self.assertEqual(error.exception.code, "UNSAFE_PATH")
        self.assertEqual(note.read_bytes(), original)

    def test_linked_ancestor_is_rejected_before_scan(self):
        area = self.vault / "UAML"
        relocated = self.vault / "original-area"
        self.assertTrue(relocated.is_relative_to(self.base))
        area.rename(relocated)
        self.link_directory(area, relocated)
        with patch("uaml.knowledge.scan", side_effect=AssertionError("linked area scanned")):
            with self.assertRaises(UamlError) as error:
                search(self.git, self.registry, "Python")
        self.assertEqual(error.exception.code, "UNSAFE_PATH")

    def test_knowledge_keeps_the_project_snapshot_used_for_the_grant(self):
        manifest, _ = binding.load_project(self.git)
        changed, _ = binding.load_project(self.git)
        changed["project"]["id"] = str(uuid4())
        verify_link = binding.verify_link

        def change_after_grant(*args):
            path = verify_link(*args)
            (self.repo / ".uaml/project.yaml").write_bytes(yaml_bytes(changed))
            return path

        with patch("uaml.binding.verify_link", side_effect=change_after_grant):
            authorized, _, _ = authorize(self.git, self.registry)
        self.assertEqual(authorized, manifest)
        with self.assertRaises(UamlError) as error:
            authorize(self.git, self.registry)
        self.assertEqual(error.exception.code, "CHECKOUT_UNTRUSTED")

    def test_get_discards_content_when_checkout_grant_is_revoked(self):
        header, body = self.note()
        add(self.git, self.registry, self.source(header, body))

        def revoke_after_read(path):
            note = record(path)
            binding.untrust(self.git, self.registry)
            return note

        with patch("uaml.knowledge.record", side_effect=revoke_after_read):
            with self.assertRaises(UamlError) as error:
                get(self.git, self.registry, header["id"])
        self.assertEqual(error.exception.code, "CHECKOUT_UNTRUSTED")
        self.assertNotIn(body, error.exception.message)

    def test_search_discards_results_if_selected_vault_changes(self):
        header, body = self.note()
        add(self.git, self.registry, self.source(header, body))
        replica = self.base / "other Vault"
        shutil.copytree(self.vault, replica)

        def change_selection(root):
            results = scan(root)
            registry.register(self.registry, replica, select=True)
            return results

        with patch("uaml.knowledge.scan", side_effect=change_selection) as scanned:
            with self.assertRaises(UamlError) as error:
                search(self.git, self.registry, "Python")
        scanned.assert_called_once()
        self.assertEqual(error.exception.code, "WRITE_CONFLICT")
        self.assertEqual(registry.selected(registry.load(self.registry), self.vault_id), replica)

    def test_search_refuses_a_replaced_catalog_before_reading_notes(self):
        header, body = self.note()
        add(self.git, self.registry, self.source(header, body))
        original = self.vault / "original catalog"

        def swap_after_enumeration(root):
            entries = catalog_entries(root)
            root.rename(original)
            root.mkdir()
            (root / f"{header['id']}.md").write_bytes(markdown(header, "Other contents."))
            return entries

        with (patch("uaml.knowledge.catalog_entries", side_effect=swap_after_enumeration),
              patch("uaml.knowledge.read_at_most", side_effect=AssertionError("read replaced catalog"))):
            with self.assertRaises(UamlError) as error:
                search(self.git, self.registry, "Python")
        self.assertEqual(error.exception.code, "KNOWLEDGE_DIRECTORY_CHANGED")
        self.assertTrue((original / f"{header['id']}.md").exists())

    def test_search_refuses_a_catalog_that_changed_after_its_last_note(self):
        header, body = self.note()
        add(self.git, self.registry, self.source(header, body))

        def add_after_parse(path, data):
            note = parse_record(path, data)
            parent = path.parent
            before = parent.stat()
            (parent / "added.md").write_bytes(b"new fixture")
            os.utime(parent, ns=(before.st_atime_ns, before.st_mtime_ns + 1_000_000_000))
            return note

        with patch("uaml.knowledge.parse_record", side_effect=add_after_parse):
            with self.assertRaises(UamlError) as error:
                search(self.git, self.registry, "Python")
        self.assertEqual(error.exception.code, "KNOWLEDGE_DIRECTORY_CHANGED")

    def test_explicit_replica_comparison_rejects_a_linked_root(self):
        private = self.vault / "Personal"
        private.mkdir()
        self.link_directory(self.vault / "UAML/Knowledge", private)
        with patch("uaml.knowledge.scan", side_effect=AssertionError("linked replica scanned")):
            report = replicas.compare(self.git, self.registry, True)
        self.assertEqual(report["status"], "REPLICA_UNVERIFIED")
        self.assertIn("UNSAFE_PATH", {item["code"] for item in report["diagnostics"]})

    def test_file_in_place_of_knowledge_directory_has_stable_diagnostic(self):
        root = self.vault / "UAML/Knowledge"
        root.write_bytes(b"keep this user file")
        with self.assertRaises(UamlError) as error:
            search(self.git, self.registry, "Python")
        self.assertEqual(error.exception.code, "UNSAFE_PATH")
        self.assertEqual(root.read_bytes(), b"keep this user file")


    def test_linked_note_is_not_read_by_any_knowledge_entrypoint(self):
        # Hard links are available to normal users on both NTFS and Linux.
        header, body = self.note()
        source = self.source(header, body)
        root = self.vault / "UAML/Knowledge"
        root.mkdir()
        target = root / source.name
        os.link(source, target)
        original = source.read_bytes()
        incoming = self.base / "import.md"
        incoming.write_bytes(original)

        def guarded_read(path, *args):
            self.assertNotEqual(path, target, "linked note opened")
            return read_at_most(path, *args)

        with (patch("uaml.formats.read_at_most", side_effect=guarded_read),
              patch("uaml.knowledge.read_at_most", side_effect=guarded_read)):
            for operation in (lambda: get(self.git, self.registry, header["id"]),
                              lambda: add(self.git, self.registry, incoming)):
                with self.assertRaises(UamlError) as error:
                    operation()
                self.assertEqual(error.exception.code, "UNSAFE_PATH")
            report = search(self.git, self.registry, "Python")
            self.assertEqual(report["status"], "DEGRADED")
            self.assertEqual(report["results"], [])
            self.assertIn("UNSAFE_PATH", {d["code"] for d in report["diagnostics"]})
        self.assertTrue(source.samefile(target))
        self.assertEqual(source.read_bytes(), original)
