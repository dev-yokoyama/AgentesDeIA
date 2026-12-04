import argparse
import hashlib
import json
import re
import sqlite3
import subprocess
import sys
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = ROOT / "data" / "advanced_reports"
REVIEW_DB = ROOT / "data" / "hermes_reviews.db"
SECRET_PATTERN = re.compile(
    r'(?i)(password|passwd|secret|token|api[_-]?key)'
    r'(\s*[:=]\s*)(["\']?)[^"\'\s,;]+'
)


def redact(text):
    return SECRET_PATTERN.sub(
        lambda m: m.group(1) + m.group(2) + "[REDACTED]",
        str(text)
    )


def database():
    REVIEW_DB.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(REVIEW_DB)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS reviews (
            finding_id TEXT PRIMARY KEY,
            status TEXT NOT NULL,
            note TEXT DEFAULT '',
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    return conn


def finding_identity(item):
    raw = "|".join([
        str(item.get("rule_id") or item.get("rule") or ""),
        str(item.get("file") or item.get("path") or ""),
        str(item.get("line", "?")),
        str(item.get("title") or item.get("name") or "")
    ])
    return hashlib.sha256(raw.encode()).hexdigest()


def extract_findings(report):
    findings = []
    seen = set()

    def walk(value, agent="Geral"):
        if isinstance(value, dict):
            rule = value.get("rule_id") or value.get("rule")
            file_path = value.get("file") or value.get("path")

            if rule and file_path:
                fid = finding_identity(value)

                if fid not in seen:
                    seen.add(fid)
                    findings.append({
                        "id": fid,
                        "rule": str(rule),
                        "agent": str(value.get("agent") or agent),
                        "title": str(
                            value.get("title") or
                            value.get("name") or rule
                        ),
                        "severity": str(
                            value.get("severity") or "Não informada"
                        ),
                        "file": str(file_path),
                        "line": value.get("line", "?"),
                        "description": str(
                            value.get("description") or
                            "O agente não forneceu uma descrição."
                        ),
                        "recommendation": str(
                            value.get("recommendation") or
                            value.get("suggestion") or
                            "Revisar manualmente."
                        ),
                        "evidence": redact(value.get("evidence") or ""),
                        "confidence": str(
                            value.get("confidence") or "Não informada"
                        )
                    })

            for key, child in value.items():
                if isinstance(child, (dict, list)):
                    walk(child, key.replace("_", " ").title())

        elif isinstance(value, list):
            for child in value:
                walk(child, agent)

    walk(report)
    return findings


def source_context(file_path, line, radius=3):
    path = Path(file_path)

    if not path.is_file():
        return "Arquivo não disponível para leitura."

    try:
        number = int(line)
        if number < 1:
            return "Número de linha inválido."

        lines = path.read_text(
            encoding="utf-8", errors="replace"
        ).splitlines()

        if number > len(lines):
            return "A linha informada não existe mais no arquivo."

        start = max(1, number - radius)
        end = min(len(lines), number + radius)

        result = []
        for index in range(start, end + 1):
            content = redact(lines[index - 1])
            marker = ">>" if index == number else "  "
            result.append(f"{marker} {index:5}: {content}")

        return "\n".join(result)

    except (ValueError, OSError) as error:
        return f"Não foi possível ler o contexto: {error}"


def review_status(fid):
    with database() as conn:
        row = conn.execute(
            "SELECT status FROM reviews WHERE finding_id = ?",
            (fid,)
        ).fetchone()
    return row[0] if row else "Pendente"


def save_review(fid, status, note=""):
    with database() as conn:
        conn.execute("""
            INSERT INTO reviews (
                finding_id, status, note, updated_at
            )
            VALUES (?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(finding_id) DO UPDATE SET
                status = excluded.status,
                note = excluded.note,
                updated_at = CURRENT_TIMESTAMP
        """, (fid, status, note))
        conn.commit()


def render_report(report, findings, project):
    lines = [
        "=" * 78,
        "HERMES - RELATÓRIO FINAL DE ANÁLISE",
        "=" * 78,
        f"Projeto: {project}",
        f"Data: {datetime.now().astimezone().isoformat()}",
        f"Ocorrências identificadas: {len(findings)}",
        "",
        "IMPORTANTE:",
        "Os resultados são indicações automatizadas e precisam de revisão.",
        "Ausência de ocorrências não comprova ausência de vulnerabilidades.",
        "O Hermes não altera automaticamente o projeto analisado.",
        "",
        "=" * 78,
        "RESULTADOS DOS AGENTES",
        "=" * 78,
    ]

    agents = report.get("agents", {}) if isinstance(report, dict) else {}

    if isinstance(agents, dict):
        for name, result in agents.items():
            if isinstance(result, dict):
                status = result.get("status", "Resultado registrado")
                lines.append(f"- {name}: {status}")

    ai_review = ""
    if isinstance(agents, dict):
        ai = agents.get("ai_review", {})
        if isinstance(ai, dict):
            ai_review = str(ai.get("review") or "")

    if ai_review:
        lines.extend([
            "",
            "=" * 78,
            "AI REVIEW - ANÁLISE GERAL",
            "=" * 78,
            ai_review
        ])

    lines.extend([
        "",
        "=" * 78,
        "PROBLEMAS IDENTIFICADOS",
        "=" * 78
    ])

    for index, item in enumerate(findings, 1):
        lines.extend([
            "",
            f"[{index}] {item['title']}",
            f"Regra: {item['rule']}",
            f"Agente: {item['agent']}",
            f"Gravidade: {item['severity']}",
            f"Confiança: {item['confidence']}",
            f"Arquivo: {item['file']}",
            f"Linha: {item['line']}",
            f"Descrição: {item['description']}",
            f"Recomendação: {item['recommendation']}",
            f"Status da revisão: {review_status(item['id'])}",
            "",
            "CONTEXTO DO CÓDIGO:",
            source_context(item["file"], item["line"]),
            "",
            "EVIDÊNCIA REGISTRADA:",
            item["evidence"] or "Não registrada.",
            "-" * 78
        ])

    lines.extend([
        "",
        "FIM DO RELATÓRIO",
        "A confirmação de cada ocorrência depende da revisão humana."
    ])

    return "\n".join(lines)


def review_interactively(findings):
    if not findings:
        print("\nNenhuma ocorrência disponível para revisão.")
        return

    print("\n" + "=" * 70)
    print("REVISÃO MANUAL DOS RESULTADOS")
    print("=" * 70)
    print("1 = Confirmado | 2 = Falso positivo | 3 = Pendente")
    print("Enter = Pular | q = Encerrar revisão")

    for index, item in enumerate(findings, 1):
        print("\n" + "-" * 70)
        print(f"{index}/{len(findings)} - {item['title']}")
        print(f"Regra: {item['rule']} | Agente: {item['agent']}")
        print(f"Gravidade: {item['severity']}")
        print(f"Arquivo: {item['file']} | Linha: {item['line']}")
        print(item["description"])
        print("\nContexto:")
        print(source_context(item["file"], item["line"]))

        current = review_status(item["id"])
        print(f"\nRevisão atual: {current}")

        choice = input(
            "\nSua decisão [1/2/3/Enter/q]: "
        ).strip().lower()

        if choice == "q":
            break

        mapping = {
            "1": "Confirmado",
            "2": "Falso positivo",
            "3": "Pendente"
        }

        if choice in mapping:
            note = input("Observação (opcional): ").strip()
            save_review(item["id"], mapping[choice], note)
            print("Revisão salva.")
        elif choice == "":
            print("Ocorrência mantida sem alteração.")
        else:
            print("Opção inválida. Nenhuma alteração realizada.")


def latest_report():
    files = sorted(
        REPORT_DIR.glob("*.json"),
        key=lambda path: path.stat().st_mtime,
        reverse=True
    )
    return files[0] if files else None


def execute_analysis(project):
    command = [
        sys.executable,
        "-m",
        "agent.advanced.integrated_runner",
        str(project)
    ]

    print("\nIniciando análise completa do Hermes...")
    print("Todos os agentes serão executados automaticamente.\n")

    result = subprocess.run(command, cwd=ROOT)

    if result.returncode != 0:
        raise RuntimeError(
            "O orquestrador terminou com erro. "
            "Consulte as mensagens acima."
        )


def main():
    parser = argparse.ArgumentParser(
        description="Hermes - análise completa de projetos"
    )
    parser.add_argument("project", help="Pasta do projeto")
    parser.add_argument(
        "--review",
        action="store_true",
        help="Abrir revisão manual depois da análise"
    )
    parser.add_argument(
        "--report-only",
        action="store_true",
        help="Gerar TXT a partir do relatório mais recente"
    )

    args = parser.parse_args()
    project = Path(args.project).expanduser().resolve()

    if not args.report_only:
        if not project.is_dir():
            parser.error("A pasta do projeto não existe.")
        execute_analysis(project)

    report_path = latest_report()

    if not report_path:
        raise RuntimeError("Nenhum relatório JSON foi encontrado.")

    report = json.loads(report_path.read_text(encoding="utf-8"))
    findings = extract_findings(report)

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    txt_path = REPORT_DIR / f"final_{stamp}.txt"

    content = render_report(report, findings, project)
    txt_path.write_text(content, encoding="utf-8")

    print("\n" + "=" * 70)
    print("ANÁLISE FINALIZADA")
    print("=" * 70)
    print(f"Projeto: {project}")
    print(f"Relatório original: {report_path}")
    print(f"Relatório detalhado: {txt_path}")
    print(f"Ocorrências identificadas: {len(findings)}")
    print(f"Revisões confirmadas: {sum(review_status(x['id']) == 'Confirmado' for x in findings)}")
    print(f"Falsos positivos: {sum(review_status(x['id']) == 'Falso positivo' for x in findings)}")
    print(f"Pendentes: {sum(review_status(x['id']) == 'Pendente' for x in findings)}")

    if args.review:
        review_interactively(findings)

    print("\nHermes não modificou o projeto analisado.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nOperação interrompida pelo usuário.")
        sys.exit(130)
    except Exception as error:
        print(f"\nERRO: {error}")
        sys.exit(1)
