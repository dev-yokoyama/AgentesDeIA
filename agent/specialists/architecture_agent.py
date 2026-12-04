import os
import re
from pathlib import Path

IGNORED = {
    ".git", ".venv", "venv", "node_modules",
    "target", "build", "dist", "__pycache__", ".idea"
}

SOURCE_EXTENSIONS = {
    ".py", ".java", ".js", ".ts", ".tsx", ".jsx"
}


class ArchitectureAgent:
    name = "Architecture Agent"

    def analyze_project(self, project_path):
        root = Path(project_path).expanduser().resolve()

        if not root.is_dir():
            raise ValueError(f"Projeto inválido: {root}")

        findings = []
        files_analyzed = 0
        languages = set()
        source_files = []

        for current, dirs, files in os.walk(root, followlinks=False):
            dirs[:] = [
                d for d in dirs
                if d not in IGNORED
                and not (Path(current) / d).is_symlink()
            ]

            for filename in files:
                path = Path(current) / filename

                if path.is_symlink():
                    continue

                if path.suffix.lower() not in SOURCE_EXTENSIONS:
                    continue

                try:
                    if path.stat().st_size > 1_000_000:
                        continue

                    lines = path.read_text(
                        encoding="utf-8",
                        errors="replace"
                    ).splitlines()
                except OSError:
                    continue

                files_analyzed += 1
                languages.add(path.suffix.lower())

                source_files.append((path, lines))

                if len(lines) > 400:
                    findings.append({
                        "rule_id": "ARC001",
                        "severity": "MEDIUM",
                        "title": "Arquivo muito extenso",
                        "file": str(path),
                        "line": 1,
                        "description": (
                            f"Arquivo possui {len(lines)} linhas. "
                            "Avalie separar responsabilidades."
                        )
                    })

                if path.suffix.lower() == ".java":
                    classes = sum(
                        1 for line in lines
                        if re.search(r"\bclass\s+\w+", line)
                    )

                    if classes > 8:
                        findings.append({
                            "rule_id": "ARC002",
                            "severity": "LOW",
                            "title": "Muitas classes no mesmo arquivo",
                            "file": str(path),
                            "line": 1,
                            "description": (
                                f"Foram identificadas {classes} classes."
                            )
                        })

        # ARC003: Controller com dependência direta de Repository.
        for path, lines in source_files:
            if path.suffix.lower() != ".java":
                continue

            content = "\n".join(lines)

            is_controller = (
                "controller" in path.name.lower()
                or bool(re.search(r"\bclass\s+\w*Controller\b", content))
                or bool(re.search(r"@RestController|@Controller", content))
            )

            if not is_controller:
                continue

            repository_dependency = (
                bool(re.search(r"\bimport\s+[\w.]*Repository\s*;", content))
                or bool(re.search(
                    r"\b\w+Repository\s+\w+\s*[;,)=]",
                    content
                ))
                or bool(re.search(
                    r"\b\w+Repository\s*\(",
                    content
                ))
            )

            if repository_dependency:
                findings.append({
                    "rule_id": "ARC003",
                    "severity": "MEDIUM",
                    "title": "Controller depende diretamente de Repository",
                    "file": str(path),
                    "line": 1,
                    "description": (
                        "O Controller parece acessar um Repository "
                        "diretamente. Considere delegar as operações "
                        "à camada de Service."
                    )
                })

        return {
            "agent": self.name,
            "project_path": str(root),
            "files_analyzed": files_analyzed,
            "languages": sorted(languages),
            "total": len(findings),
            "findings": findings
        }
