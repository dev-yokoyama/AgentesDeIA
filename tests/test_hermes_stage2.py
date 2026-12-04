import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from threat_intelligence.inventory import inventory_project
from security.owasp_analyzer import OwaspAnalyzer
from testing.testing_agent import TestingAgent, read_coverage
from threat_intelligence.engine import ThreatIntelligenceEngine


class HermesStage2Tests(unittest.TestCase):

    def test_python_inventory(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "requirements.txt").write_text(
                "requests==2.31.0\nflask==3.0.0\n"
            )

            deps = inventory_project(root)

            self.assertEqual(len(deps), 2)
            self.assertEqual(deps[0]["ecosystem"], "PyPI")

    def test_npm_inventory(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            lock = {
                "packages": {
                    "": {},
                    "node_modules/express": {
                        "version": "4.18.2"
                    }
                }
            }

            (root / "package-lock.json").write_text(json.dumps(lock))

            deps = inventory_project(root)

            self.assertEqual(len(deps), 1)
            self.assertEqual(deps[0]["name"], "express")

    def test_maven_inventory(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)

            pom = """<project>
                <dependencies>
                    <dependency>
                        <groupId>org.example</groupId>
                        <artifactId>demo</artifactId>
                        <version>1.2.0</version>
                    </dependency>
                </dependencies>
            </project>"""

            (root / "pom.xml").write_text(pom)

            deps = inventory_project(root)

            self.assertEqual(len(deps), 1)
            self.assertEqual(deps[0]["name"], "org.example:demo")

    def test_owasp_detects_permissive_cors(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "config.properties").write_text(
                'Access-Control-Allow-Origin="*"\n'
            )

            result = OwaspAnalyzer().analyze_project(root)

            self.assertEqual(result["total"], 1)

    def test_testing_agent_reports_missing_coverage(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "app.py").write_text("print('hello')")

            result = TestingAgent().analyze_project(root)

            self.assertFalse(result["coverage"]["available"])

    def test_coverage_xml(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "coverage.xml").write_text(
                '<coverage line-rate="0.75"></coverage>'
            )

            result = read_coverage(root)

            self.assertTrue(result["available"])
            self.assertEqual(result["line_coverage_percent"], 75.0)


if __name__ == "__main__":
    unittest.main()
