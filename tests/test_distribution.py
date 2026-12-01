from io import BytesIO
from pathlib import Path
import tarfile
import tempfile
import unittest
import zipfile

from scripts.verify_distribution import ROOT, audit_sdist, audit_wheel, requirement, safe_names, sdist_sources


class DistributionTests(unittest.TestCase):
    def test_unsafe_archive_paths_are_rejected(self):
        for name in ("", ".", "/absolute", "../outside", "a/../../outside", "a//alias", "a/./alias", "C:/local", "a\\b", "pkg/.venv/secret", "pkg/.uaml-local/registry.json"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                safe_names([name])

    def test_normal_archive_paths_are_accepted(self):
        safe_names(["uaml/cli.py", "package/docs/MIGRATION-GUIDE.md", "package/tests/test_migration.py"])

    def test_dependency_order_and_case_are_compared_consistently(self):
        self.assertEqual(requirement("PyYAML>=6.0.2,<7"), requirement("pyyaml<7,>=6.0.2"))

    def test_wheel_without_required_modules_is_rejected(self):
        with tempfile.TemporaryDirectory(prefix="uaml-bad-wheel-") as folder:
            path = Path(folder) / "incomplete.whl"
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("uaml/__init__.py", "")
            with self.assertRaises(ValueError):
                audit_wheel(path)

    def test_wheel_rejects_replaced_module_with_the_expected_filename(self):
        with tempfile.TemporaryDirectory(prefix="uaml-replaced-wheel-") as folder:
            path = Path(folder) / "replaced.whl"
            with zipfile.ZipFile(path, "w") as archive:
                for source in (ROOT / "src/uaml").glob("*.py"):
                    payload = source.read_bytes()
                    if source.name == "cli.py":
                        payload += b"\n# differs from reviewed source\n"
                    archive.writestr("uaml/" + source.name, payload)
            with self.assertRaisesRegex(ValueError, "Wheel module differs"):
                audit_wheel(path)

    def test_source_archive_checks_bytes_and_rejects_extra_memory_files(self):
        cases = ((None, None), ("LICENSE", "file differs"), ("docs/memory/HANDOFF.md", "unexpected files"))
        with tempfile.TemporaryDirectory(prefix="uaml-sdist-check-") as folder:
            path = Path(folder) / "source.tar.gz"
            sources = sdist_sources(ROOT)
            for changed, diagnostic in cases:
                with self.subTest(changed=changed):
                    payloads = {name: source.read_bytes() for name, source in sources.items()}
                    if changed:
                        payloads[changed] = b"Different synthetic payload."
                    with tarfile.open(path, "w:gz") as archive:
                        for name, payload in payloads.items():
                            member = tarfile.TarInfo("package/" + name)
                            member.size = len(payload)
                            archive.addfile(member, BytesIO(payload))
                    if diagnostic:
                        with self.assertRaisesRegex(ValueError, diagnostic):
                            audit_sdist(path)
                    else:
                        audit_sdist(path)

    def test_wheel_with_private_payload_is_rejected(self):
        with tempfile.TemporaryDirectory(prefix="uaml-private-wheel-") as folder:
            path = Path(folder) / "private.whl"
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr(".uaml-local/registry.json", "{}")
            with self.assertRaises(ValueError):
                audit_wheel(path)
