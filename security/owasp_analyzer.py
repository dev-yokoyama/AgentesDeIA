import os
import re
from pathlib import Path

IGNORED = {
    ".git", ".venv", "venv", "node_modules",
    "target", "build", "dist", "__pycache__", ".idea"
}

RULES = [
    {
        "id": "OWASP001",
        "pattern": re.compile(r"(?i)Access-Control-Allow-Origin\s*[:=]\s*['\"]\*"),
        "title": "CORS permissivo",
        "owasp": "API8:2023 - Security Misconfiguration",
        "mitre": None,
        "description": (
            "Foi encontrada uma configuração CORS com origem curinga. "
            "Verifique se ela é adequada ao ambiente."
        )
    },
    {
        "id": "OWASP002",
        "pattern": re.compile(r"(?i)debug\s*[:=]\s*(true|True)"),
        "title": "Modo debug habilitado",
        "owasp": "API8:2023 - Security Misconfiguration",
        "mitre": None,
        "description": (
            "Configuração de debug habilitada. Verifique se não está "
            "ativa em ambiente de produção."
        )
    },
    {
        "id": "OWASP003",
        "pattern": re.compile(r"(?i)Access-Control-Allow-Credentials\s*[:=]\s*true"),
        "title": "CORS permite credenciais",
        "owasp": "API8:2023 - Security Misconfiguration",
        "mitre": None,
        "description": (
            "Revise a combinação de credenciais e origens permitidas no CORS."
        )
    },
    {
        "id": "OWASP004",
        "pattern": re.compile(r"(?i)spring\.h2\.console\.enabled\s*=\s*true"),
        "title": "Console H2 habilitado",
        "owasp": "API8:2023 - Security Misconfiguration",
        "mitre": None,
        "description": (
            "Verifique se o console H2 está restrito e desabilitado "
            "em ambientes de produção."
        )
    }
]


class OwaspAnalyzer:
    def analyze_project(self, project_path):
        root = Path(project_path).expanduser().resolve()

        if not root.is_dir():
            raise FileNotFoundError(root)

        findings = []

        extensions = {
            ".py", ".java", ".js", ".ts", ".yml",
            ".yaml", ".properties", ".json", ".xml", ".env"
        }

        for current, dirs, files in os.walk(root, followlinks=False):
            dirs[:] = [
                d for d in dirs
                if d not in IGNORED and not (Path(current) / d).is_symlink()
            ]

            for filename in files:
                path = Path(current) / filename

                if path.is_symlink() or path.suffix.lower() not in extensions:
                    continue

                try:
                    if path.stat().st_size > 1_000_000:
                        continue

                    lines = path.read_text(
                        encoding="utf-8", errors="replace"
                    ).splitlines()
                except OSError:
                    continue

                for number, line in enumerate(lines, 1):
                    for rule in RULES:
                        if rule["pattern"].search(line):
                            findings.append({
                                "rule_id": rule["id"],
                                "severity": "MEDIUM",
                                "title": rule["title"],
                                "file": str(path),
                                "line": number,
                                "description": rule["description"],
                                "owasp": rule["owasp"],
                                "mitre_context": rule["mitre"],
                                "confidence": "medium"
                            })

        return {
            "agent": "OWASP Configuration Agent",
            "total": len(findings),
            "findings": findings
        }
