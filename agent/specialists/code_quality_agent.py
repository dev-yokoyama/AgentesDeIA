import os
import re
from pathlib import Path

IGNORED = {
    ".git", ".venv", "venv", "node_modules",
    "target", "build", "dist", "__pycache__", ".idea"
}

class CodeQualityAgent:
    name = "Code Quality Agent"

    def analyze_project(self, project_path):
        root = Path(project_path).expanduser().resolve()

        if not root.is_dir():
            raise FileNotFoundError(root)

        findings = []
        files_analyzed = 0

        for current, dirs, files in os.walk(root, followlinks=False):
            dirs[:] = [
                d for d in dirs
                if d not in IGNORED and not (Path(current) / d).is_symlink()
            ]

            for filename in files:
                path = Path(current) / filename

                if path.is_symlink() or path.suffix.lower() not in {
                    ".py", ".java", ".js", ".ts"
                }:
                    continue

                try:
                    if path.stat().st_size > 1_000_000:
                        continue
                    lines = path.read_text(
                        encoding="utf-8", errors="replace"
                    ).splitlines()
                except OSError:
                    continue

                files_analyzed += 1

                for number, line in enumerate(lines, 1):
                    if len(line) > 160:
                        findings.append({
                            "rule_id": "QUAL001",
                            "severity": "LOW",
                            "title": "Linha muito extensa",
                            "file": str(path),
                            "line": number,
                            "description": "Avalie melhorar a legibilidade."
                        })

                    if re.search(r"\b(TODO|FIXME|HACK)\b", line):
                        findings.append({
                            "rule_id": "QUAL002",
                            "severity": "LOW",
                            "title": "Comentário pendente",
                            "file": str(path),
                            "line": number,
                            "description": "Existe uma tarefa ou revisão pendente."
                        })

        return {
            "agent": self.name,
            "files_analyzed": files_analyzed,
            "total": len(findings),
            "findings": findings
        }
