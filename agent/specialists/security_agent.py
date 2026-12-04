from pathlib import Path
from security.code_analyzer import CodeAnalyzer

class SecurityAgent:
    name = "Security Agent"

    def __init__(self):
        self.analyzer = CodeAnalyzer()

    def analyze_project(self, project_path):
        result = self.analyzer.analyze_project(project_path)

        findings = result["findings"]

        return {
            "agent": self.name,
            "project_path": result["project_path"],
            "files_analyzed": result["files_analyzed"],
            "total": len(findings),
            "high": sum(f["severity"] == "HIGH" for f in findings),
            "medium": sum(f["severity"] == "MEDIUM" for f in findings),
            "low": sum(f["severity"] == "LOW" for f in findings),
            "findings": findings
        }
