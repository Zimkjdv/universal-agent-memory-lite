import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from uaml.errors import UamlError
from uaml.formats import frontmatter, json_bytes, parse_json, parse_yaml, read_bytes
from uaml.paths import inside, relative_path


class ParsingTests(unittest.TestCase):
    def test_rejects_yaml_alias_tags_merge_duplicates_and_multiple_documents(self):
        values = ["key: 1\nkey: 2", "key: &a text\nother: *a", "key: !!python/object:bad {}",
                  "<<: {}", "key: 1\n---\nkey: 2", "1: value", "key: [" * 20]
        for value in values:
            with self.subTest(value=value), self.assertRaises(UamlError):
                parse_yaml(value)

    def test_yaml_dates_and_times_remain_json_compatible_strings(self):
        import json
        from uaml.formats import safe_metadata

        value = parse_yaml("date: 2026-11-21\nupdated_at: 2026-11-21T08:30:00Z\nnested: [2026-11-21]\n")
        self.assertEqual(value["date"], "2026-11-21")
        self.assertEqual(value["updated_at"], "2026-11-21T08:30:00Z")
        self.assertEqual(value["nested"], ["2026-11-21"])
        safe_metadata(value)
        self.assertEqual(json.loads(json.dumps(value)), value)

    def test_json_and_yaml_reject_nonfinite_numbers(self):
        for value in ("NaN", "Infinity", "-Infinity", "1e9999", "-1e9999"):
            with self.subTest(format="json", value=value):
                with self.assertRaises(UamlError) as error:
                    parse_json(('{"number": ' + value + '}').encode())
                self.assertEqual(error.exception.code, "MEMORY_CORRUPT")
        for value in (".nan", ".inf", "-.Inf", "1.0e+9999"):
            with self.subTest(format="yaml", value=value):
                with self.assertRaises(UamlError) as error:
                    parse_yaml("number: " + value)
                self.assertEqual(error.exception.code, "MEMORY_CORRUPT")

    def test_finite_json_and_yaml_numbers_remain_supported(self):
        for value in (parse_json(b'{"number": 1.25, "nested": [-2e-3, 0, true, null]}'),
                      parse_yaml("number: 1.25\nnested: [-0.002, 0, true, null]")):
            self.assertEqual(value, {"number": 1.25, "nested": [-0.002, 0, True, None]})

    def test_unpaired_surrogates_are_rejected_in_keys_and_nested_values(self):
        cases = (
            (parse_json, br'{"\ud800": "value"}'),
            (parse_json, br'{"many": ["value", {"nested": "\udfff"}]}'),
            (parse_yaml, r'"\uD800": value'),
            (parse_yaml, r'many: [value, {nested: "\uDFFF"}]'),
        )
        for parser, source in cases:
            with self.subTest(parser=parser.__name__, source=source), self.assertRaises(UamlError) as error:
                parser(source)
            self.assertEqual(error.exception.code, "MEMORY_CORRUPT")

    def test_valid_non_bmp_unicode_round_trips_through_utf8(self):
        expected = {"火箭": "🚀"}
        self.assertEqual(parse_json(br'{"\u706b\u7bad":"\ud83d\ude80"}'), expected)
        self.assertEqual(parse_yaml(r'火箭: "\U0001F680"'), expected)
        self.assertEqual(parse_json(json_bytes(expected)), expected)

    def test_collection_depth_limit_applies_to_json_and_yaml(self):
        for parser, wrap in ((parse_json, lambda sequence: ('{"items": ' + sequence + '}').encode()),
                             (parse_yaml, lambda sequence: "items: " + sequence)):
            for nested in (15, 16):
                source = wrap("[" * nested + "null" + "]" * nested)
                with self.subTest(parser=parser.__name__, nested=nested):
                    if nested == 15:
                        self.assertIn("items", parser(source))
                    else:
                        with self.assertRaises(UamlError) as error:
                            parser(source)
                        self.assertEqual(error.exception.code, "MEMORY_CORRUPT")

    def test_unicode_frontmatter_and_crlf(self):
        header, body = frontmatter("---\r\ntitle: 中文\r\n---\r\n# 內容\r\n".encode())
        self.assertEqual(header["title"], "中文")
        self.assertEqual(body, "# 內容\n")

    def test_json_duplicate_keys_rejected(self):
        with self.assertRaises(UamlError):
            parse_json(b'{"schema_version": 1, "schema_version": 2}')

    def test_rejects_oversize_and_invalid_utf8(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "large"
            path.write_bytes(b"x" * (256 * 1024 + 1))
            with self.assertRaises(UamlError) as error:
                read_bytes(path)
            self.assertEqual(error.exception.code, "DOCUMENT_TOO_LARGE")
        with self.assertRaises(UamlError):
            parse_json(b'\xff')

    def test_rejects_nonportable_and_traversal_paths(self):
        for value in ("../private", "a/../../b", "C:/secret", "//host/share", "a\\b", ".git/../file",
                      "a//b", "a/./b", "file:stream", "CON.md", "a/NUL", "a.", "https://x", "a\x00b"):
            with self.subTest(value=value), self.assertRaises(UamlError):
                relative_path(value)
        self.assertEqual(relative_path("docs/中文 with spaces.md"), "docs/中文 with spaces.md")

    def test_windows_device_aliases_are_rejected_on_every_platform(self):
        for name in ("Work/COM¹.md", "lpt²", "LPT³.notes", "ConIn$", "CONOUT$.log", "folder/NUL .md"):
            with self.subTest(name=name), self.assertRaises(UamlError) as error:
                relative_path(name)
            self.assertEqual(error.exception.code, "UNSAFE_PATH")
        for name in ("docs/COM¹-log.md", "conin.txt", ".uaml/console.md", "COM四.md"):
            self.assertEqual(relative_path(name), name)

    def test_rejects_directory_junction_escape_on_windows(self):
        import os
        import subprocess
        if os.name != "nt":
            self.skipTest("Windows junction-specific case")
        with TemporaryDirectory() as folder:
            root, outside = Path(folder) / "root", Path(folder) / "outside"
            root.mkdir()
            outside.mkdir()
            junction = root / "linked"
            result = subprocess.run(["cmd.exe", "/d", "/c", "mklink", "/J", str(junction), str(outside)], capture_output=True)
            if result.returncode:
                self.skipTest("This Windows environment cannot create a junction")
            try:
                with self.assertRaises(UamlError) as error:
                    inside(root, "linked/secret.md")
                self.assertEqual(error.exception.code, "UNSAFE_PATH")
            finally:
                junction.rmdir()
