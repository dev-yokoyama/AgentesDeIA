from pathlib import Path
import re

IGNORED_DIRS = {
    ".git", ".venv", "venv", "__pycache__", "node_modules",
    "target", "build", "dist", ".idea", ".gradle"
}

TEST_NAMES = (
    "test_", "_test.", ".test.", ".spec.", "tests", "test"
)

ASSERTION_PATTERNS = [
    re.compile(r"\bassert\b"),
    re.compile(r"\bassertEquals\b|\bassertNotEquals\b|\bassertTrue\b|\bassertFalse\b"),
    re.compile(r"\bexpect\s*\("),
    re.compile(r"\bshould\b"),
    re.compile(r"\bassertThat\b"),
]

MOCK_PATTERNS = [
    re.compile(r"\b(mock|Mock|Mockito|patch|monkeypatch|jest\.fn|vi\.fn)\b")
]

EDGE_CASE_PATTERNS = [
    re.compile(r"(?i)\b(null|none|nil|empty|blank|invalid|boundary|edge.?case)\b"),
    re.compile(r"(?i)\b(raises|assertRaises|assertThrows|rejects|throws)\b"),
    re.compile(r"(?i)\b(unauthorized|forbidden|not.?found|bad.?request)\b"),
]

class TestingAgent:
    def analyze(self, project_path):
        root = Path(project_path).expanduser().resolve()
        if not root.is_dir():
            raise ValueError(f"Project directory does not exist: {root}")

        test_files = []
        source_files = []
        coverage_files = []
        findings = []

        for path in self._files(root):
            relative = str(path.relative_to(root))
            name = path.name.lower()

            if name in {"coverage.xml", "lcov.info"}:
                coverage_files.append(relative)
                continue

            if self._is_test_file(path):
                test_files.append(path)
            elif path.suffix.lower() in {
                ".py", ".java", ".js", ".jsx", ".ts", ".tsx",
                ".php", ".go", ".rb", ".cs"
            }:
                source_files.append(path)

        test_metrics = {
            "files_with_tests": len(test_files),
            "assertion_files": 0,
            "mock_files": 0,
            "edge_case_files": 0,
        }

        for path in test_files:
            try:
                content = path.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue

            relative = str(path.relative_to(root))
            has_assertion = any(p.search(content) for p in ASSERTION_PATTERNS)
            has_mock = any(p.search(content) for p in MOCK_PATTERNS)
            has_edge_case = any(p.search(content) for p in EDGE_CASE_PATTERNS)

            if has_assertion:
                test_metrics["assertion_files"] += 1
            else:
                findings.append(self._finding(
                    "TEST002", "MEDIUM", relative,
                    "No recognizable assertion found in this test file.",
                    "Review whether the tests verify observable behavior. Add assertions for expected results and failures."
                ))

            if has_mock:
                test_metrics["mock_files"] += 1
            if has_edge_case:
                test_metrics["edge_case_files"] += 1

        if not test_files:
            findings.append(self._finding(
                "TEST001", "HIGH", "",
                "No test files were detected using common naming conventions.",
                "Create tests for critical business rules, validation, error handling and persistence behavior."
            ))
        elif test_files and test_metrics["edge_case_files"] == 0:
            findings.append(self._finding(
                "TEST003", "LOW", "",
                "No recognizable edge-case or failure scenario was detected in the test files.",
                "Review null or empty inputs, invalid data, boundary values and expected exceptions."
            ))

        if not coverage_files:
            findings.append(self._finding(
                "TEST004", "INFO", "",
                "No coverage report (coverage.xml or lcov.info) was found.",
                "Generate a coverage report using the project's existing test tooling. Hermes does not execute project tests automatically."
            ))

        return {
            "agent": "Testing Agent",
            "project": str(root),
            "source_files": len(source_files),
            "test_files": len(test_files),
            "coverage_reports": coverage_files,
            "metrics": test_metrics,
            "findings_count": len(findings),
            "findings": findings,
            "notice": "Heuristic test review. File-level indicators do not prove that tests are correct or meaningful."
        }

    def _files(self, root):
        for current, dirs, files in __import__("os").walk(root, followlinks=False):
            dirs[:] = [
                d for d in dirs
                if d not in IGNORED_DIRS
                and not (Path(current) / d).is_symlink()
            ]
            for filename in files:
                path = Path(current) / filename
                if path.is_symlink():
                    continue
                if path.suffix.lower() in {
                    ".py", ".java", ".js", ".jsx", ".ts", ".tsx",
                    ".php", ".go", ".rb", ".cs", ".xml", ".info"
                }:
                    yield path

    @staticmethod
    def _is_test_file(path):
        name = path.name.lower()
        parts = {part.lower() for part in path.parts}
        return (
            any(marker in name for marker in TEST_NAMES)
            or "tests" in parts
            or "test" in parts
        )

    @staticmethod
    def _finding(rule_id, severity, file, description, recommendation):
        return {
            "rule_id": rule_id,
            "agent": "Testing Agent",
            "title": description.split(".")[0],
            "severity": severity,
            "file": file,
            "line": None,
            "description": description,
            "recommendation": recommendation,
            "confidence": "low",
        }
