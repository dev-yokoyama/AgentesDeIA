import tempfile
import unittest
from pathlib import Path

from agent.specialists.security_agent import SecurityAgent


class SecurityAgentTest(unittest.TestCase):

    def test_detects_eval_and_possible_secret(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary)

            source = project / "example.py"
            source.write_text(
                'password = "senha_teste_123"\n'
                'result = eval(user_input)\n',
                encoding="utf-8"
            )

            agent = SecurityAgent()
            result = agent.analyze_project(project)

            detected_rules = {
                finding["rule_id"]
                for finding in result["findings"]
            }

            self.assertIn("PY001", detected_rules)
            self.assertIn("SEC001", detected_rules)
            self.assertEqual(result["total"], 2)

    def test_ignores_virtual_environment(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary)
            virtual_env = project / ".venv"
            virtual_env.mkdir()

            (virtual_env / "example.py").write_text(
                "eval(user_input)",
                encoding="utf-8"
            )

            result = SecurityAgent().analyze_project(project)

            self.assertEqual(result["total"], 0)

    def test_reports_missing_project(self):
        with tempfile.TemporaryDirectory() as temporary:
            missing = Path(temporary) / "missing"

            with self.assertRaises(ValueError):
                SecurityAgent().analyze_project(missing)


if __name__ == "__main__":
    unittest.main()
