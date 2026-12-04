import tempfile
import unittest
from pathlib import Path

from agent.orchestrator import HermesOrchestrator


class HermesOrchestratorTests(unittest.TestCase):

    def test_coordinates_both_agents(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            (root / "example.py").write_text(
                'password = "senha_teste_123"\n'
                'result = eval(user_input)\n',
                encoding="utf-8"
            )

            orchestrator = HermesOrchestrator()
            result = orchestrator.analyze_project(root)

            self.assertTrue(result["success"])
            self.assertIn(
                "Security Agent",
                result["completed_agents"]
            )
            self.assertIn(
                "Architecture Agent",
                result["completed_agents"]
            )
            self.assertIsNotNone(result["security"])
            self.assertIsNotNone(result["architecture"])
            self.assertGreaterEqual(result["total_findings"], 1)

    def test_invalid_project_reports_agent_errors(self):
        orchestrator = HermesOrchestrator()

        result = orchestrator.analyze_project(
            "/caminho/que/nao/existe/hermes"
        )

        self.assertFalse(result["success"])
        self.assertEqual(len(result["errors"]), 2)


if __name__ == "__main__":
    unittest.main()
