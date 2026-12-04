import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch

from threat_intelligence.inventory import discover_dependencies
from threat_intelligence.repository import ThreatRepository
from threat_intelligence.engine import ThreatIntelligenceEngine


class ThreatIntelligenceTests(unittest.TestCase):

    def test_reads_pinned_python_dependency(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            (root / "requirements.txt").write_text(
                "requests==2.31.0\n"
                "flask>=2.0\n",
                encoding="utf-8"
            )

            dependencies, warnings = discover_dependencies(root)

            self.assertEqual(len(dependencies), 1)
            self.assertEqual(dependencies[0]["name"], "requests")
            self.assertEqual(dependencies[0]["version"], "2.31.0")

    def test_reads_node_lockfile(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            (root / "package-lock.json").write_text(
                """
                {
                  "lockfileVersion": 3,
                  "packages": {
                    "": {},
                    "node_modules/express": {
                      "version": "4.18.2"
                    }
                  }
                }
                """,
                encoding="utf-8"
            )

            dependencies, warnings = discover_dependencies(root)

            self.assertEqual(len(dependencies), 1)
            self.assertEqual(dependencies[0]["name"], "express")
            self.assertEqual(dependencies[0]["ecosystem"], "npm")

    def test_saves_cisa_kev_records(self):
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / "threat.db"
            repository = ThreatRepository(database)

            repository.save_kev([{
                "cveID": "CVE-2025-12345",
                "vendorProject": "Example",
                "product": "Example Product",
                "vulnerabilityName": "Example vulnerability",
                "dateAdded": "2025-01-01",
                "shortDescription": "Test record",
                "requiredAction": "Update software",
                "knownRansomwareCampaignUse": "Unknown",
            }])

            self.assertIn(
                "CVE-2025-12345",
                repository.get_kev_ids()
            )

    def test_matches_osv_vulnerability_with_kev(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            (root / "requirements.txt").write_text(
                "requests==2.31.0\n",
                encoding="utf-8"
            )

            engine = ThreatIntelligenceEngine()
            engine.repository = ThreatRepository(
                root / "threat.db"
            )

            engine.repository.save_kev([{
                "cveID": "CVE-2025-12345",
            }])

            fake_vulnerability = {
                "id": "GHSA-test-1234",
                "summary": "Example security advisory",
                "aliases": ["CVE-2025-12345"],
                "references": [],
            }

            with patch(
                "threat_intelligence.engine.query_osv",
                return_value=[fake_vulnerability]
            ):
                result = engine.scan_project(root)

            self.assertEqual(result["vulnerabilities_found"], 1)
            self.assertEqual(result["kev_findings"], 1)
            self.assertTrue(result["findings"][0]["is_kev"])


if __name__ == "__main__":
    unittest.main()
