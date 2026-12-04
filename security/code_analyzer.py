import os
import re
from pathlib import Path

MAX_FILE_SIZE = 1_000_000

EXTENSIONS = {
    ".py", ".java", ".js", ".jsx", ".ts", ".tsx",
    ".sql", ".xml", ".yml", ".yaml", ".json",
    ".properties", ".env", ".php", ".go"
}

IGNORED_DIRS = {
    ".git", ".venv", "venv", "__pycache__",
    "node_modules", "target", "build", "dist",
    ".idea", ".gradle", ".pytest_cache"
}

RULES = [
    (
        "PY001", "Uso de eval", "HIGH",
        re.compile(r"\beval\s*\("),
        "Uso de eval pode executar expressões dinâmicas. Revise a necessidade."
    ),
    (
        "PY002", "Uso de exec", "HIGH",
        re.compile(r"\bexec\s*\("),
        "Uso de exec pode executar código dinâmico. Revise a origem dos dados."
    ),
    (
        "SEC001", "Possível segredo no código", "HIGH",
        re.compile(
            r"(?i)\b(password|passwd|secret|api_key|access_token)"
            r"\s*[:=]\s*['\"][^'\"]{5,}['\"]"
        ),
        "Possível credencial hardcoded. Verifique se o valor é real."
    ),
    (
        "SEC002", "Possível SQL dinâmico", "MEDIUM",
        re.compile(
            r"(?i)(execute|query)\s*\(\s*(f['\"]|['\"].*\+)"
        ),
        "Possível montagem dinâmica de SQL. Prefira consultas parametrizadas."
    ),
    (
        "JAVA001", "Execução de processo externo", "MEDIUM",
        re.compile(r"Runtime\.getRuntime\(\)\.exec"),
        "Execução de processo externo. Revise validação e controle dos argumentos."
    ),
    (
        "SEC003", "Possível desativação de validação TLS", "HIGH",
        re.compile(
            r"(?i)(trustAllCertificates|trustAllCerts|"
            r"disableSslVerification|InsecureTrustManager)"
        ),
        "Possível desativação de validação TLS. Revise a configuração."
    ),
]

def analyze_file(file_path):
    path = Path(file_path)

    if not path.is_file() or path.is_symlink():
        return []

    if path.suffix.lower() not in EXTENSIONS:
        return []

    try:
        if path.stat().st_size > MAX_FILE_SIZE:
            return []

        content = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []

    findings = []

    for line_number, line in enumerate(content.splitlines(), start=1):
        for rule_id, name, severity, pattern, description in RULES:
            if pattern.search(line):
                findings.append({
                    "rule_id": rule_id,
                    "name": name,
                    "severity": severity,
                    "line": line_number,
                    "file": str(path),
                    "description": description,
                    "evidence": line.strip()[:240],
                    "confidence": "medium"
                })

    return findings


class CodeAnalyzer:
    def analyze_project(self, project_path):
        root = Path(project_path).expanduser().resolve()

        if not root.is_dir():
            raise FileNotFoundError(f"Projeto não encontrado: {root}")

        findings = []
        files_analyzed = 0

        for current, dirs, files in os.walk(root, followlinks=False):
            dirs[:] = [
                d for d in dirs
                if d not in IGNORED_DIRS
                and not (Path(current) / d).is_symlink()
            ]

            for filename in files:
                path = Path(current) / filename

                if path.is_symlink():
                    continue

                if path.suffix.lower() not in EXTENSIONS:
                    continue

                if path.stat().st_size > MAX_FILE_SIZE:
                    continue

                files_analyzed += 1
                findings.extend(analyze_file(path))

        return {
            "project_path": str(root),
            "files_analyzed": files_analyzed,
            "total": len(findings),
            "findings": findings
        }

    def analyze(self, file_path):
        path = Path(file_path).expanduser()

        if path.is_dir():
            return self.analyze_project(path)["findings"]

        if not path.is_file():
            raise FileNotFoundError(f"Arquivo não encontrado: {path}")

        return analyze_file(path)
