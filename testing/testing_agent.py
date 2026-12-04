import os
import xml.etree.ElementTree as ET
from pathlib import Path

IGNORED = {
    ".git", ".venv", "venv", "node_modules",
    "target", "build", "dist", "__pycache__", ".idea"
}

TEST_MARKERS = (
    "test_", "_test.", ".test.", ".spec.",
    "Test.java", "Tests.java"
)


def read_coverage(root):
    coverage_xml = root / "coverage.xml"

    if coverage_xml.exists():
        try:
            tree = ET.parse(coverage_xml)
            report = tree.getroot()

            rate = report.attrib.get("line-rate")

            if rate is not None:
                return {
                    "available": True,
                    "source": "coverage.xml",
                    "line_coverage_percent": round(float(rate) * 100, 2)
                }
        except (ET.ParseError, OSError, ValueError):
            pass

    lcov = root / "lcov.info"

    if lcov.exists():
        try:
            found = 0
            hit = 0

            for line in lcov.read_text(
                encoding="utf-8", errors="replace"
            ).splitlines():
                if line.startswith("LF:"):
                    found += int(line[3:])
                elif line.startswith("LH:"):
                    hit += int(line[3:])

            if found:
                return {
                    "available": True,
                    "source": "lcov.info",
                    "line_coverage_percent": round(hit / found * 100, 2)
                }
        except (OSError, ValueError):
            pass

    return {
        "available": False,
        "source": None,
        "line_coverage_percent": None
    }


class TestingAgent:
    name = "Testing Agent"

    def analyze_project(self, project_path):
        root = Path(project_path).expanduser().resolve()

        if not root.is_dir():
            raise FileNotFoundError(root)

        source_files = []
        test_files = []

        for current, dirs, files in os.walk(root, followlinks=False):
            dirs[:] = [
                d for d in dirs
                if d not in IGNORED and not (Path(current) / d).is_symlink()
            ]

            for filename in files:
                path = Path(current) / filename

                if path.is_symlink():
                    continue

                if path.suffix.lower() not in {
                    ".py", ".java", ".js", ".ts", ".tsx", ".jsx"
                }:
                    continue

                if any(marker in filename for marker in TEST_MARKERS):
                    test_files.append(str(path))
                else:
                    source_files.append(str(path))

        coverage = read_coverage(root)
        findings = []

        if source_files and not test_files:
            findings.append({
                "rule_id": "TEST001",
                "severity": "MEDIUM",
                "title": "Nenhum arquivo de teste identificado",
                "description": (
                    "Não foram encontrados arquivos com nomenclatura comum "
                    "de testes. Isso não prova ausência de testes."
                )
            })

        if not coverage["available"]:
            findings.append({
                "rule_id": "TEST002",
                "severity": "LOW",
                "title": "Relatório de cobertura não encontrado",
                "description": (
                    "Não foi encontrado coverage.xml ou lcov.info. "
                    "A cobertura real não pode ser calculada nesta análise."
                )
            })

        return {
            "agent": self.name,
            "source_files": len(source_files),
            "test_files": len(test_files),
            "coverage": coverage,
            "findings": findings,
            "total": len(findings)
        }
