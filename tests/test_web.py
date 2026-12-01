import http.client
import json
import threading
import unittest

from uaml.cli import parser
from uaml.web import MAX_REQUEST_BYTES, RequestParser, WebServer
from uaml.web_actions import ACTIONS, arguments

from .test_knowledge import KnowledgeWorkspace


class WebArgumentTests(unittest.TestCase):
    def test_each_operation_maps_browser_fields_to_supported_cli_arguments(self):
        cli = parser(RequestParser)
        for name, operation in ACTIONS.items():
            with self.subTest(action=name):
                values = {}
                for field in operation["fields"]:
                    if field["kind"] == "flag":
                        value = True
                    elif field["kind"] == "select":
                        value = next(iter(field["options"]))
                    elif field["kind"] == "number":
                        value = field["min"]
                    else:
                        value = "--sample with spaces"
                    values[field["name"]] = value
                args = cli.parse_args(arguments(operation, values))
                self.assertEqual(args.command, operation["command"][0])
                self.assertIsNone(args.registry)
        args = cli.parse_args(arguments(ACTIONS["knowledge-search"], {"query": "--repo=/other"}))
        self.assertEqual(args.query, "--repo=/other")
        with self.assertRaises(ValueError):
            arguments(ACTIONS["knowledge-search"], {"query": "Python", "limit": True})


class WebTests(KnowledgeWorkspace):
    def setUp(self):
        super().setUp()
        self.server = WebServer(self.repo, self.registry, 0)
        self.addCleanup(self.server.server_close)
        worker = threading.Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True)
        worker.start()
        self.addCleanup(worker.join)
        self.addCleanup(self.server.shutdown)

    def request(self, method, path, body=None, headers=None):
        connection = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=15)
        try:
            connection.request(method, path, body, headers or {})
            response = connection.getresponse()
            return response.status, response.headers, response.read()
        finally:
            connection.close()

    def operation(self, action, values=None, *, confirmed=False, http_status=200):
        status, _, raw = self.request("POST", "/api/run",
                                      json.dumps({"action": action, "values": values or {}, "confirmed": confirmed}),
                                      {"Content-Type": "application/json", "X-UAML-Token": self.server.token})
        self.assertEqual(status, http_status, raw)
        payload = json.loads(raw)
        return payload.get("result", payload)

    def test_assets_and_api_are_bound_to_the_local_session(self):
        status, headers, body = self.request("GET", "/")
        self.assertEqual(status, 200)
        self.assertEqual(self.server.server_address[0], "127.0.0.1")
        self.assertIn("frame-ancestors 'none'", headers["Content-Security-Policy"])
        self.assertEqual(headers["Cache-Control"], "no-store")
        token = self.server.token
        self.assertNotIn(token.encode(), body)
        for asset in ("/app.js", "/app.css"):
            with self.subTest(asset=asset):
                status, _, content = self.request("GET", asset)
                self.assertEqual(status, 200)
                self.assertNotIn(token.encode(), content)
        self.assertEqual(self.request("GET", "/../docs/guides/WEB-UI.md")[0], 404)
        authorized = {"X-UAML-Token": token}
        for route, headers in (
            ("/", {"Host": "other.invalid"}),
            ("/api/config", {}),
            ("/api/config", {"X-UAML-Token": "wrong"}),
            ("/api/config", {**authorized, "Origin": "http://other.invalid"}),
        ):
            with self.subTest(route=route, headers=headers):
                self.assertEqual(self.request("GET", route, headers=headers)[0], 403)
        origin = f"http://127.0.0.1:{self.server.server_port}"
        status, _, raw = self.request("GET", "/api/config", headers={**authorized, "Origin": origin})
        self.assertEqual(status, 200)
        self.assertNotIn(token.encode(), raw)
        config = json.loads(raw)
        self.assertEqual(config["repo"], str(self.repo))
        self.assertEqual(config["registry"], str(self.registry))
        self.assertEqual(set(config["actions"]), set(ACTIONS))
        search = config["actions"]["knowledge-search"]
        self.assertNotIn("command", search)
        self.assertTrue(all("argument" not in field for field in search["fields"]))
        self.assertEqual(self.request("POST", "/api/run", b"{}", authorized)[0], 415)
        json_headers = {**authorized, "Content-Type": "application/json"}
        self.assertEqual(self.request("POST", "/api/run", b"{" * (MAX_REQUEST_BYTES + 1), json_headers)[0], 413)
        self.assertEqual(self.request("POST", "/api/run", b'{"action": "doctor", "repo": "another"}', json_headers)[0], 400)
        self.assertEqual(self.operation("shell", http_status=400)["status"], "COMMAND_INVALID")

    def test_checkpoint_requires_confirmation_and_recovers_the_written_snapshot(self):
        before = self.operation("recover")
        self.assertEqual(before["status"], "RECOVERED")
        checkpoint = self.repo / "docs/memory/checkpoint.json"
        original = checkpoint.read_bytes()
        denied = self.operation("checkpoint", http_status=409)
        self.assertEqual(denied["status"], "WEB_CONFIRM_REQUIRED")
        self.assertEqual(checkpoint.read_bytes(), original)
        saved = self.operation("checkpoint", {"agent": "web-test"}, confirmed=True)
        self.assertEqual(saved["status"], "CHECKPOINT_SAVED")
        after = self.operation("recover")
        self.assertEqual(after["status"], "RECOVERED")
        self.assertTrue(all(source["checkpoint_verified"] for source in after["sources"]))
        self.assertEqual(after["sources"][0]["metadata"]["snapshot_id"], saved["snapshot_id"])
        self.assertNotEqual(checkpoint.read_bytes(), original)

    def test_knowledge_search_obeys_checkout_grants_after_revocation(self):
        self.assertEqual(self.operation("project-trust", {"knowledge": "read"}, confirmed=True)["status"], "TRUSTED")
        header, body = self.note(body="# Local knowledge\n\n<script>Example text</script>\n")
        values = {"file": str(self.source(header, body))}
        self.assertEqual(self.operation("knowledge-add", values, confirmed=True)["status"], "KNOWLEDGE_ACCESS_DENIED")
        self.assertEqual(self.operation("project-trust", {"knowledge": "write"}, confirmed=True)["status"], "TRUSTED")
        self.assertEqual(self.operation("knowledge-add", values, confirmed=True)["status"], "KNOWLEDGE_ADDED")
        result = self.operation("knowledge-search", {"query": "Python", "component": "python", "version": "3.12"})
        self.assertEqual(result["total_matches"], 1)
        self.assertEqual(result["results"][0]["id"], header["id"])
        note = self.operation("knowledge-get", {"id": header["id"]})
        self.assertIn("<script>Example text</script>", note["untrusted_markdown"])
        self.assertEqual(self.operation("project-trust", {"knowledge": "none"}, confirmed=True)["status"], "TRUSTED")
        self.assertEqual(self.operation("knowledge-search", {"query": "Python"})["status"], "KNOWLEDGE_ACCESS_DENIED")

    def test_migration_apply_checks_the_reviewed_hash(self):
        rules = self.repo / ".uaml/.gitattributes"
        preview = self.operation("migration-preview")
        self.assertEqual(preview["status"], "MIGRATION_RULES_PREVIEW")
        self.assertFalse(rules.exists())
        wrong_plan = self.operation("migration-apply", {"plan_hash": "0" * 64}, confirmed=True)
        self.assertEqual(wrong_plan["status"], "WRITE_CONFLICT")
        self.assertFalse(rules.exists())
        applied = self.operation("migration-apply", {"plan_hash": preview["plan_hash"]}, confirmed=True)
        self.assertEqual(applied["status"], "MIGRATION_RULES_INSTALLED")
        self.assertEqual(rules.read_text(encoding="utf-8"), preview["files"][".uaml/.gitattributes"])
