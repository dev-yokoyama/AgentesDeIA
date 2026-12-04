import tempfile
import unittest
from pathlib import Path

from agent.advanced.security_agent import SecurityAgent
from agent.advanced.testing_agent import TestingAgent


class AdvancedSecurityAgentTests(unittest.TestCase):
    def test_detects_multiple_security_patterns(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "app.py").write_text(
                'password = "example-secret-value"\n'
                'result = eval(user_input)\n'
                'subprocess.run(command, shell=True)\n',
                encoding="utf-8"
            )

            result = SecurityAgent().analyze(root)
            rules = {f["rule_id"] for f in result["findings"]}

            self.assertIn("SEC001", rules)
            self.assertIn("SEC003", rules)
            self.assertIn("SEC004", rules)

    def test_secret_evidence_is_redacted(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "config.py").write_text(
                'api_key = "my-private-example-key"\n',
                encoding="utf-8"
            )

            result = SecurityAgent().analyze(root)
            evidence = result["findings"][0]["evidence"]

            self.assertNotIn("my-private-example-key", evidence)
            self.assertIn("REDACTED", evidence)

    def test_ignores_virtual_environment(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ignored = root / ".venv"
            ignored.mkdir()
            (ignored / "danger.py").write_text("eval(value)\n", encoding="utf-8")

            result = SecurityAgent().analyze(root)
            self.assertEqual(result["files_scanned"], 0)
            self.assertEqual(result["findings_count"], 0)

    def test_invalid_project(self):
        with self.assertRaises(ValueError):
            SecurityAgent().analyze("/path/that/does/not/exist")


class AdvancedTestingAgentTests(unittest.TestCase):
    def test_detects_tests_and_assertions(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "service.py").write_text("def add(a, b): return a + b\n", encoding="utf-8")
            (root / "test_service.py").write_text(
                "def test_add():\n    assert 1 + 2 == 3\n"
                "def test_invalid():\n    assert value is None\n",
                encoding="utf-8"
            )

            result = TestingAgent().analyze(root)
            self.assertEqual(result["test_files"], 1)
            self.assertEqual(result["metrics"]["assertion_files"], 1)
            self.assertNotIn("TEST001", {f["rule_id"] for f in result["findings"]})

    def test_detects_missing_tests(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "service.py").write_text("def add(a, b): return a + b\n", encoding="utf-8")

            result = TestingAgent().analyze(root)
            rules = {f["rule_id"] for f in result["findings"]}

            self.assertIn("TEST001", rules)

    def test_detects_test_without_assertion(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "test_service.py").write_text(
                "def test_service():\n    result = 1 + 1\n",
                encoding="utf-8"
            )

            result = TestingAgent().analyze(root)
            rules = {f["rule_id"] for f in result["findings"]}

            self.assertIn("TEST002", rules)

    def test_invalid_project(self):
        with self.assertRaises(ValueError):
            TestingAgent().analyze("/path/that/does/not/exist")


if __name__ == "__main__":
    unittest.main()
