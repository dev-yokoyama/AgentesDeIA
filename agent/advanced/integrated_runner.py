import argparse
import json
from datetime import datetime
from pathlib import Path

from agent.orchestrator import HermesOrchestrator
from agent.advanced.security_agent import SecurityAgent
from agent.advanced.testing_agent import TestingAgent
from agent.advanced.knowledge_base import KnowledgeBase
from agent.advanced.ai_review_agent import AIReviewAgent


def run_integrated_analysis(project_path):
    project = Path(project_path).expanduser().resolve()

    if not project.is_dir():
        raise ValueError(f"Projeto não encontrado: {project}")

    print("[Hermes] Executando Orchestrator principal...")
    base_result = HermesOrchestrator().analyze_project(str(project))

    if not isinstance(base_result, dict):
        raise RuntimeError("Orchestrator retornou resultado inválido.")

    print("[Hermes] Executando Security Agent avançado...")
    security_result = SecurityAgent().analyze(project)

    print("[Hermes] Executando Testing Agent avançado...")
    testing_result = TestingAgent().analyze(project)

    knowledge = KnowledgeBase()

    print("[Hermes] Recuperando conhecimento técnico...")
    security_result["findings"] = knowledge.enrich_findings(
        security_result.get("findings", [])
    )
    testing_result["findings"] = knowledge.enrich_findings(
        testing_result.get("findings", [])
    )

    security_result["knowledge_base"] = knowledge.stats()
    testing_result["knowledge_base"] = knowledge.stats()

    print("[Hermes] Solicitando revisão ao Llama local...")
    ai_review = AIReviewAgent().review(
        security_result,
        testing_result
    )

    agents = base_result.get("agents", {})
    if not isinstance(agents, dict):
        agents = {}

    agents["security_advanced"] = security_result
    agents["testing_advanced"] = testing_result
    agents["ai_review"] = ai_review

    base_result["agents"] = agents
    base_result["advanced_agents"] = {
        "security": security_result,
        "testing": testing_result,
    }
    base_result["ai_review"] = ai_review

    base_result["advanced_summary"] = {
        "security_findings": security_result["findings_count"],
        "testing_findings": testing_result["findings_count"],
        "advanced_findings_total": (
            security_result["findings_count"]
            + testing_result["findings_count"]
        ),
        "knowledge_documents": knowledge.stats()["documents"],
        "ai_review_status": ai_review["status"],
    }

    base_result["analysis_mode"] = "read_only"
    base_result["project_path"] = str(project)

    return base_result


def main():
    parser = argparse.ArgumentParser(
        description="Hermes - análise integrada com IA local"
    )
    parser.add_argument("project", help="Caminho do projeto")
    args = parser.parse_args()

    try:
        result = run_integrated_analysis(args.project)

        output_dir = Path("data/advanced_reports")
        output_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        project_name = Path(args.project).resolve().name
        report_path = output_dir / f"{project_name}_{timestamp}.json"

        report_path.write_text(
            json.dumps(
                result,
                indent=2,
                ensure_ascii=False,
                default=str
            ),
            encoding="utf-8"
        )

        print("\n" + "=" * 65)
        print("RELATÓRIO INTEGRADO DO HERMES")
        print("=" * 65)

        print(f"Projeto: {args.project}")

        for name, agent_result in result["advanced_agents"].items():
            print(
                f"\n{name}: "
                f"{agent_result['findings_count']} possíveis problemas"
            )

            for finding in agent_result.get("findings", []):
                print(
                    f"  [{finding['rule_id']}] "
                    f"{finding['severity']} - "
                    f"{finding['description']}"
                )

                for reference in finding.get("knowledge_references", []):
                    print(
                        f"    Referência técnica: "
                        f"{reference['title']} ({reference['file']})"
                    )

        review = result["ai_review"]

        print("\n" + "=" * 65)
        print("HERMES AI REVIEW")
        print("=" * 65)
        print(f"Status: {review['status']}")
        print(f"Modelo: {review['model']}")
        print(review["review"])

        if review.get("error"):
            print(f"Detalhe: {review['error']}")

        print("\nRESUMO")
        print(json.dumps(
            result["advanced_summary"],
            indent=2,
            ensure_ascii=False
        ))

        print(f"\nRelatório salvo em: {report_path}")
        print("Modo: somente leitura")

    except Exception as error:
        print(f"\nERRO NA ANÁLISE: {error}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
