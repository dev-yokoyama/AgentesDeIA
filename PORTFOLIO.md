# Hermes — Local AI Code Review Assistant

Hermes is a local-first software project analysis assistant built with Python.

## Capabilities

- Multi-agent project analysis coordinated by an orchestrator.
- Security pattern detection.
- Architecture and code quality checks.
- Test-suite inspection.
- OWASP-related configuration checks.
- Dependency vulnerability intelligence using OSV and CISA KEV.
- Local AI-assisted review through Ollama.
- JSON and human-readable TXT reports.
- Manual finding review with SQLite persistence.
- Read-only analysis by default.

## Architecture

- Python
- Ollama
- Local LLM
- SQLite
- Static analysis
- Multi-agent orchestration
- Automated unit tests

## Run

```bash
source .venv/bin/activate
python -m agent.advanced.final_cli /path/to/project
```

Run and review findings interactively:

```bash
python -m agent.advanced.final_cli /path/to/project --review
```

Generate a TXT report from the latest JSON report:

```bash
python -m agent.advanced.final_cli /path/to/project --report-only
```

## Safety and limitations

Hermes is an assistant for code review, not a guarantee of security.
Static-analysis rules can produce false positives and miss issues.
The AI review is advisory and must be checked by a developer.
Project tests and project code are not executed by the analysis runner.
The tool does not automatically modify analyzed projects.
External vulnerability intelligence requires internet access.
