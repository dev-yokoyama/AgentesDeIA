from pathlib import Path
import re

IGNORED_DIRS = {
    ".git", ".venv", "venv", "__pycache__", "node_modules",
    "target", "build", "dist", ".idea", ".gradle"
}

SOURCE_EXTENSIONS = {
    ".py", ".java", ".js", ".jsx", ".ts", ".tsx",
    ".php", ".go", ".rb", ".cs", ".sql", ".yaml",
    ".yml", ".properties", ".xml", ".json", ".env"
}

RULES = [
    {
        "id": "SEC001",
        "name": "Possible hardcoded secret",
        "severity": "HIGH",
        "pattern": re.compile(
            r"""(?i)\b(password|passwd|secret|api[_-]?key|access[_-]?token)\b"""
            r"""\s*[:=]\s*["'][^"']{4,}["']"""
        ),
        "description": "Possible credential or secret stored directly in source code.",
        "recommendation": "Move the secret to a protected environment variable or secret manager. Rotate it if it was exposed."
    },
    {
        "id": "SEC002",
        "name": "Possible SQL injection through string concatenation",
        "severity": "HIGH",
        "pattern": re.compile(
            r"""(?i)(execute|executemany|createQuery|prepareStatement)\s*\("""
            r"""[^)\n]*(\+\s*[A-Za-z_$]|\$\{|\{\s*[A-Za-z_$])"""
        ),
        "description": "A database query may be assembled using dynamic string concatenation.",
        "recommendation": "Use parameterized queries or prepared statements. Validate input separately."
    },
    {
        "id": "SEC003",
        "name": "Unsafe dynamic code execution",
        "severity": "HIGH",
        "pattern": re.compile(r"\b(eval|exec)\s*\("),
        "description": "Dynamic code execution was detected.",
        "recommendation": "Avoid evaluating dynamically supplied strings. Use explicit parsing and allowlisted operations."
    },
    {
        "id": "SEC004",
        "name": "Subprocess with shell enabled",
        "severity": "HIGH",
        "pattern": re.compile(r"subprocess\.(run|Popen|call|check_output)\s*\([^)\n]*shell\s*=\s*True"),
        "description": "A subprocess call enables shell interpretation.",
        "recommendation": "Prefer argument lists with shell=False. Validate any externally supplied arguments."
    },
    {
        "id": "SEC005",
        "name": "Java Runtime command execution",
        "severity": "HIGH",
        "pattern": re.compile(r"Runtime\.getRuntime\(\)\.exec\s*\("),
        "description": "Java code invokes an operating-system command.",
        "recommendation": "Avoid shell command construction. If process execution is necessary, use fixed executables and validated argument lists."
    },
    {
        "id": "SEC006",
        "name": "TLS certificate verification disabled",
        "severity": "HIGH",
        "pattern": re.compile(r"(?i)(verify\s*=\s*False|trustAll|trust_all|checkServerIdentity\s*:\s*false)"),
        "description": "TLS certificate verification may be disabled.",
        "recommendation": "Keep certificate and hostname verification enabled. Use a trusted certificate chain."
    },
    {
        "id": "SEC007",
        "name": "Wildcard CORS configuration",
        "severity": "MEDIUM",
        "pattern": re.compile(r"""(?i)(allowedOrigins|allowedorigins|Access-Control-Allow-Origin)\s*[:=(]\s*["']\*["']"""),
        "description": "A wildcard CORS origin may allow requests from untrusted websites.",
        "recommendation": "Restrict allowed origins to the exact trusted domains required by the application."
    },
]

class SecurityAgent:
    def __init__(self, max_file_size=1_000_000):
        self.max_file_size = max_file_size

    def analyze(self, project_path):
        root = Path(project_path).expanduser().resolve()
        if not root.is_dir():
            raise ValueError(f"Project directory does not exist: {root}")

        findings = []
        scanned = 0

        for path in self._files(root):
            try:
                if path.stat().st_size > self.max_file_size:
                    continue
                content = path.read_text(encoding="utf-8", errors="replace")
            except (OSError, UnicodeError):
                continue

            scanned += 1
            for line_number, line in enumerate(content.splitlines(), 1):
                stripped = line.strip()
                if not stripped or stripped.startswith(("#", "//", "*")):
                    continue

                for rule in RULES:
                    if rule["pattern"].search(line):
                        findings.append({
                            "rule_id": rule["id"],
                            "agent": "Security Agent",
                            "title": rule["name"],
                            "severity": rule["severity"],
                            "file": str(path.relative_to(root)),
                            "line": line_number,
                            "description": rule["description"],
                            "recommendation": rule["recommendation"],
                            "evidence": self._redact(stripped[:220]),
                            "confidence": "medium",
                        })

        return {
            "agent": "Security Agent",
            "project": str(root),
            "files_scanned": scanned,
            "findings_count": len(findings),
            "findings": findings,
            "notice": "Static pattern analysis only. Findings require human validation; absence of findings does not prove security."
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
                if path.suffix.lower() in SOURCE_EXTENSIONS or filename == ".env":
                    yield path

    @staticmethod
    def _redact(text):
        text = re.sub(
            r"""(?i)((?:password|passwd|secret|api[_-]?key|access[_-]?token)\s*[:=]\s*)["'][^"']*["']""",
            r'\1"[REDACTED]"',
            text
        )
        return text
