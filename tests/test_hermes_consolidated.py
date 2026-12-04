import tempfile
import unittest
from pathlib import Path

from agent.discovery.project_discovery import (
    discover_projects, resolve_project
)
from security.code_analyzer import CodeAnalyzer
from agent.specialists.architecture_agent import ArchitectureAgent
from testing.testing_agent import TestingAgent
from reports.repository import ReportRepository

class HermesConsolidatedTests(unittest.TestCase):

    def test_discovery_detects_project(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            project = root / "sample"
            project.mkdir()
            (project / "pom.xml").write_text("<project/>")

            results = discover_projects(root)

            self.assertEqual(len(results), 1)
            self.assertEqual(results[0]["name"], "sample")

    def test_resolve_project_by_name(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            project = root / "sample"
            project.mkdir()
            (project / "pom.xml").write_text("<project/>")

            resolved = resolve_project("sample", root)

            self.assertEqual(resolved, project.resolve())

    def test_security_analyzes_project_directory(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "app.py").write_text("eval(user_input)")

            result = CodeAnalyzer().analyze_project(root)

            self.assertEqual(result["total"], 1)
            self.assertEqual(result["findings"][0]["rule_id"], "PY001")

    def test_architecture_agent(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "App.java").write_text(
                "public class App {\n" + "\n".join(["// line"] * 405)
            )

            result = ArchitectureAgent().analyze_project(root)

            self.assertGreaterEqual(result["total"], 1)

    def test_testing_agent_detects_tests(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "app.py").write_text("print('hello')")
            (root / "test_app.py").write_text("def test_app(): pass")

            result = TestingAgent().analyze_project(root)

            self.assertEqual(result["test_files"], 1)
            self.assertEqual(result["total"], 1)
            self.assertEqual(
                result["findings"][0]["rule_id"],
                "TEST002"
            )

    def test_report_repository(self):
        with tempfile.TemporaryDirectory() as temp:
            db = Path(temp) / "reports.db"
            repository = ReportRepository(db)

            report_id = repository.save("/project", {"total": 2})
            history = repository.history()

            self.assertEqual(report_id, 1)
            self.assertEqual(history[0]["result"]["total"], 2)

if __name__ == "__main__":
    unittest.main()
