from base64 import urlsafe_b64encode
from contextlib import redirect_stdout
import csv
from hashlib import sha256
from io import BytesIO, StringIO
from pathlib import Path
import subprocess
import tarfile
import tempfile
import unittest
import zipfile
from unittest.mock import patch

from scripts.verify_distribution import (ROOT, WEB_PACKAGE_FILES, audit_entry_points, audit_sdist, audit_wheel,
                                         audit_wheel_record, requirement, safe_names, sdist_sources, verify)


class DistributionTests(unittest.TestCase):
    def test_unsafe_archive_paths_are_rejected(self):
        for name in ("", ".", "/absolute", "../outside", "a/../../outside", "a//alias", "a/./alias", "C:/local", "a\\b", "pkg/.venv/secret", "pkg/.uaml-local/registry.json"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                safe_names([name])

    def test_normal_archive_paths_are_accepted(self):
        safe_names(["uaml/cli.py", "package/docs/guides/MIGRATION-GUIDE.md", "package/tests/test_migration.py"])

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
                package = ROOT / "src/uaml"
                for source in [*package.glob("*.py"), *(package / name for name in WEB_PACKAGE_FILES)]:
                    payload = source.read_bytes()
                    if source.name == "cli.py":
                        payload += b"\n# differs from reviewed source\n"
                    archive.writestr("uaml/" + source.relative_to(package).as_posix(), payload)
            with self.assertRaisesRegex(ValueError, "Wheel module differs"):
                audit_wheel(path)

    def test_wheel_inventory_and_record_require_matching_release_and_tags(self):
        expected = "fixture_package-1.2.0"
        filename = expected + "-py3-none-any.whl"
        prefix = expected + ".dist-info/"
        wheel = b"Wheel-Version: 1.0\nRoot-Is-Purelib: true\nTag: py3-none-any\n"
        metadata = b"Name: fixture-package\nVersion: 1.2.0\nRequires-Python: >=3.11\nLicense-Expression: MIT\n"
        cases = (
            (filename, prefix, wheel, metadata, None),
            (expected + "-cp311-none-any.whl", prefix, wheel, metadata, "filename"),
            (filename, "other-1.2.0.dist-info/", wheel, metadata, "metadata directory"),
            (filename, prefix, wheel.replace(b"true", b"false"), metadata, "WHEEL metadata"),
            (filename, prefix, wheel + b"Tag: cp311-none-any\n", metadata, "WHEEL metadata"),
            (filename, prefix, wheel.replace(b"1.0", b"2.0"), metadata, "WHEEL metadata"),
            (filename, prefix, wheel, metadata + b"Name: other\n", "project configuration"),
        )
        with tempfile.TemporaryDirectory(prefix="uaml-wheel-metadata-") as folder:
            root = Path(folder)
            (root / "pyproject.toml").write_text(
                '[project]\nname = "fixture-package"\nversion = "1.2.0"\nrequires-python = ">=3.11"\ndependencies = []\n'
                '[project.scripts]\nuaml = "uaml.cli:main"\n',
                encoding="utf-8",
            )
            (root / "LICENSE").write_bytes(b"fixture license")
            (root / "src/uaml").mkdir(parents=True)
            (root / "src/uaml/__init__.py").write_bytes(b"# fixture")
            for name, info, wheel_payload, metadata_payload, diagnostic in cases:
                with self.subTest(name=name, info=info, diagnostic=diagnostic):
                    package = root / name
                    contents = {"uaml/__init__.py": b"# fixture", info + "METADATA": metadata_payload,
                                info + "WHEEL": wheel_payload, info + "licenses/LICENSE": b"fixture license",
                                info + "entry_points.txt": b"[console_scripts]\nuaml = uaml.cli:main\n",
                                info + "top_level.txt": b"uaml\n"}
                    record_text = StringIO(newline="")
                    record = csv.writer(record_text)
                    for member, data in contents.items():
                        checksum = urlsafe_b64encode(sha256(data).digest()).decode().rstrip("=")
                        record.writerow((member, "sha256=" + checksum, len(data)))
                    record.writerow((info + "RECORD", "", ""))
                    with zipfile.ZipFile(package, "w") as archive:
                        for member, data in contents.items():
                            archive.writestr(member, data)
                        archive.writestr(info + "RECORD", record_text.getvalue())
                    if diagnostic is None:
                        self.assertEqual(audit_wheel(package, root), "1.2.0")
                    else:
                        with self.assertRaisesRegex(ValueError, diagnostic):
                            audit_wheel(package, root)

    def test_entry_points_match_the_entire_declared_inventory(self):
        scripts = {"uaml": "uaml.cli:main"}
        expected = b"[console_scripts]\nuaml = uaml.cli:main\n"
        audit_entry_points(expected, scripts)
        audit_entry_points(expected.replace(b":", b" : "), scripts)
        invalid = (
            expected + b"extra = uaml.cli:main\n",
            expected + b"[gui_scripts]\nextra = uaml.cli:main\n",
            expected + b"[fixture.plugins]\nplugin = uaml.cli\n",
            expected.replace(b"uaml =", b"UAML ="),
            expected.replace(b"cli:main", b"cli:other"),
            expected + b"uaml = uaml.cli:main\n",
            b"[DEFAULT]\nuaml = uaml.cli:main\n[console_scripts]\n",
        )
        for payload in invalid:
            with self.subTest(payload=payload), self.assertRaisesRegex(ValueError, "Wheel entry point"):
                audit_entry_points(payload, scripts)

    def test_record_checks_cover_hash_size_inventory_and_self_entry(self):
        module = "uaml/cli.py"
        record = "example-1.0.dist-info/RECORD"
        data = b"module contents"
        checksum = "sha256=" + urlsafe_b64encode(sha256(data).digest()).decode().rstrip("=")
        module_row = (module, checksum, str(len(data)))
        self_row = (record, "", "")
        cases = (
            ([module_row, self_row], None),
            ([(module, checksum, "1"), self_row], "size differs"),
            ([(module, checksum[:-1] + "!", str(len(data))), self_row], "hash differs"),
            ([(module, "sha1=abc", str(len(data))), self_row], "Unsupported"),
            ([(module, "", str(len(data))), self_row], "missing"),
            ([module_row, module_row, self_row], "duplicate"),
            ([module_row, ("unlisted.py", checksum, str(len(data))), self_row], "unknown"),
            ([self_row], "missing paths"),
            ([module_row], "missing paths"),
            ([module_row, (record, "", "10")], "self-entry"),
            ([(module, checksum), self_row], "rows must contain"),
        )
        for rows, diagnostic in cases:
            with self.subTest(diagnostic=diagnostic):
                record_text = StringIO(newline="")
                csv.writer(record_text).writerows(rows)
                buffer = BytesIO()
                with zipfile.ZipFile(buffer, "w") as archive:
                    archive.writestr(module, data)
                    archive.writestr(record, record_text.getvalue())
                with zipfile.ZipFile(buffer) as archive:
                    if diagnostic is None:
                        audit_wheel_record(archive, record)
                    else:
                        with self.assertRaisesRegex(ValueError, diagnostic):
                            audit_wheel_record(archive, record)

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

    def test_install_and_hashes_use_the_same_captured_archives(self):
        with tempfile.TemporaryDirectory(prefix="uaml-artifact-input-") as folder:
            dist = Path(folder)
            wheel = dist / "fixture.whl"
            source = dist / "fixture.tar.gz"
            wheel.write_bytes(b"audited wheel bytes")
            source.write_bytes(b"audited source bytes")
            original_wheel, original_source = wheel.read_bytes(), source.read_bytes()

            def audit_copy(path):
                self.assertNotEqual(path, wheel)
                self.assertEqual(path.read_bytes(), original_wheel)
                wheel.write_bytes(b"replacement wheel")
                return "0.1.0.dev0"

            def audit_source(path):
                self.assertNotEqual(path, source)
                self.assertEqual(path.read_bytes(), original_source)
                source.write_bytes(b"replacement source")

            installed, suites = [], []

            def run_fixture(command, cwd, env, **options):
                if "install" in command:
                    self.assertEqual(command[-1].read_bytes(), original_wheel)
                    installed.append(command[-1])
                if "unittest" in command:
                    self.assertIn("-v", command)
                    suites.append(options["timeout"])
                output = b"0.1.0.dev0\n" if "--version" in command else b""
                return subprocess.CompletedProcess(command, 0, output, b"")

            with (patch("scripts.verify_distribution.audit_wheel", side_effect=audit_copy),
                  patch("scripts.verify_distribution.audit_sdist", side_effect=audit_source),
                  patch("scripts.verify_distribution.venv.EnvBuilder"),
                  patch("scripts.verify_distribution.run", side_effect=run_fixture),
                  redirect_stdout(StringIO())):
                result = verify(dist, dist)
            self.assertEqual(suites, [900])
            self.assertEqual(len(installed), 1)
            self.assertFalse(installed[0].exists())
            self.assertEqual(result["wheel_sha256"], sha256(original_wheel).hexdigest())
            self.assertEqual(result["sdist_sha256"], sha256(original_source).hexdigest())
            self.assertEqual(wheel.read_bytes(), b"replacement wheel")
            self.assertEqual(source.read_bytes(), b"replacement source")

    def test_wheel_with_private_payload_is_rejected(self):
        with tempfile.TemporaryDirectory(prefix="uaml-private-wheel-") as folder:
            path = Path(folder) / "private.whl"
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr(".uaml-local/registry.json", "{}")
            with self.assertRaises(ValueError):
                audit_wheel(path)
