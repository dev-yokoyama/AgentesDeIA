import tempfile
import unittest
from pathlib import Path

from agent.specialists.architecture_agent import ArchitectureAgent


class ArchitectureAgentTests(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.agent = ArchitectureAgent()

    def tearDown(self):
        self.temp.cleanup()

    def test_detects_long_file(self):
        file = self.root / "large.py"
        file.write_text(
            "\n".join(["value = 1"] * 401),
            encoding="utf-8"
        )

        result = self.agent.analyze_project(self.root)

        rules = [f["rule_id"] for f in result["findings"]]
        self.assertIn("ARC001", rules)

    def test_detects_controller_repository_dependency(self):
        folder = self.root / "controller"
        folder.mkdir()

        file = folder / "UserController.java"
        file.write_text(
            "import com.example.repository.UserRepository;\n"
            "public class UserController {}\n",
            encoding="utf-8"
        )

        result = self.agent.analyze_project(self.root)

        rules = [f["rule_id"] for f in result["findings"]]
        self.assertIn("ARC003", rules)

    def test_ignores_venv(self):
        folder = self.root / ".venv"
        folder.mkdir()

        file = folder / "large.py"
        file.write_text(
            "\n".join(["value = 1"] * 500),
            encoding="utf-8"
        )

        result = self.agent.analyze_project(self.root)
        self.assertEqual(result["files_analyzed"], 0)
        self.assertEqual(result["total"], 0)

    def test_invalid_project(self):
        missing = self.root / "does_not_exist"

        with self.assertRaises(ValueError):
            self.agent.analyze_project(missing)


if __name__ == "__main__":
    unittest.main()
