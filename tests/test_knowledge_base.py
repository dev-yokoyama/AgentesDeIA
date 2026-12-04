import unittest

from agent.advanced.knowledge_base import KnowledgeBase


class KnowledgeBaseTests(unittest.TestCase):

    def setUp(self):
        self.kb = KnowledgeBase()

    def test_loads_knowledge_documents(self):
        self.assertGreaterEqual(len(self.kb.documents), 8)

    def test_finds_sql_knowledge(self):
        results = self.kb.search(
            "SQL injection JDBC PreparedStatement parameterized query"
        )

        self.assertTrue(results)
        self.assertTrue(
            any("sql_injection" in item["file"] for item in results)
        )

    def test_finds_junit_knowledge(self):
        results = self.kb.search(
            "Java JUnit assertions parameterized tests"
        )

        self.assertTrue(results)
        self.assertTrue(
            any("junit" in item["file"] for item in results)
        )

    def test_finds_pytest_knowledge(self):
        results = self.kb.search(
            "Python pytest fixtures assertions parametrization"
        )

        self.assertTrue(results)
        self.assertTrue(
            any("pytest" in item["file"] for item in results)
        )

    def test_enriches_findings(self):
        findings = [{
            "rule_id": "SEC002",
            "title": "Possible SQL injection",
            "description": "Dynamic SQL query concatenation",
            "recommendation": "Use parameterized queries",
        }]

        result = self.kb.enrich_findings(findings)

        self.assertEqual(len(result), 1)
        self.assertIn("knowledge_references", result[0])
        self.assertTrue(result[0]["knowledge_references"])


if __name__ == "__main__":
    unittest.main()
