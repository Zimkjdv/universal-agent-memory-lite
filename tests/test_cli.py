import subprocess
import sys
import unittest


class CliHelpTests(unittest.TestCase):
    def test_top_level_help_describes_each_command_and_global_option_order(self):
        result = subprocess.run([sys.executable, "-m", "uaml", "--help"], capture_output=True, encoding="utf-8", check=True)
        self.assertEqual(result.stderr, "")
        commands = ("registry", "migration", "doctor", "resolve", "recover", "adapter", "validate",
                    "checkpoint", "repair", "vault", "project", "knowledge", "web")
        for command in commands:
            with self.subTest(command=command):
                self.assertRegex(result.stdout, rf"(?m)^    {command} +\S")
        self.assertIn("uaml --repo . --json recover --compact", result.stdout)
        self.assertIn('uaml --repo . --registry "../private/registry.json" knowledge search Python', result.stdout)
