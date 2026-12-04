import unittest
from types import SimpleNamespace
from unittest.mock import patch

from agent.advanced.ai_review_agent import AIReviewAgent


class AIReviewAgentTests(unittest.TestCase):

    def setUp(self):
        self.agent = AIReviewAgent()

        self.security = {
            "files_scanned": 10,
            "findings": [{
                "rule_id": "SEC001",
                "title": "Possible hardcoded secret",
                "severity": "HIGH",
                "file": "config.py",
                "line": 10,
                "description": "Possible credential stored in source.",
                "recommendation": "Use a secret manager.",
                "confidence": "medium",
                "evidence": 'password = "private-secret-value"',
                "knowledge_references": [{
                    "title": "Secrets Management",
                    "file": "secrets.md",
                    "content": "Do not store real credentials in source code."
                }],
            }],
        }

        self.testing = {
            "source_files": 8,
            "test_files": 2,
            "metrics": {
                "assertion_files": 1,
                "mock_files": 1,
                "edge_case_files": 0,
            },
            "findings": [],
        }

    def test_prompt_does_not_include_raw_secret_evidence(self):
        messages = self.agent.build_prompt(
            self.security,
            self.testing
        )

        prompt = "\n".join(item["content"] for item in messages)

        self.assertNotIn("private-secret-value", prompt)
        self.assertIn("SEC001", prompt)
        self.assertIn("Secrets Management", prompt)

    @patch("agent.advanced.ai_review_agent.ollama.chat")
    def test_successful_review(self, mock_chat):
        mock_chat.return_value = SimpleNamespace(
            message=SimpleNamespace(
                content="## Revisão\nRevisar o segredo identificado."
            )
        )

        result = self.agent.review(
            self.security,
            self.testing
        )

        self.assertEqual(result["status"], "completed")
        self.assertIn("Revisão", result["review"])
        mock_chat.assert_called_once()

    @patch("agent.advanced.ai_review_agent.ollama.chat")
    def test_model_unavailable_does_not_break_analysis(self, mock_chat):
        mock_chat.side_effect = RuntimeError("Ollama indisponível")

        result = self.agent.review(
            self.security,
            self.testing
        )

        self.assertEqual(result["status"], "unavailable")
        self.assertIn("não foi concluída", result["review"])

    @patch("agent.advanced.ai_review_agent.ollama.chat")
    def test_empty_findings_are_supported(self, mock_chat):
        mock_chat.return_value = SimpleNamespace(
            message=SimpleNamespace(
                content="Nenhum achado foi retornado."
            )
        )

        result = self.agent.review(
            {"findings": [], "files_scanned": 5},
            {"findings": [], "source_files": 3, "test_files": 1}
        )

        self.assertEqual(result["status"], "completed")


if __name__ == "__main__":
    unittest.main()
