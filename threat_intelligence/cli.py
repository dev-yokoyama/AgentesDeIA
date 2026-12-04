import argparse

from threat_intelligence.engine import ThreatIntelligenceEngine


def main():
    parser = argparse.ArgumentParser(
        description="Hermes Threat Intelligence"
    )

    parser.add_argument(
        "project",
        help="Caminho do projeto que será analisado"
    )

    args = parser.parse_args()

    engine = ThreatIntelligenceEngine()

    print("\nSincronizando catálogo CISA KEV...")

    try:
        sync = engine.synchronize()
        print(f"Fonte: {sync['source']}")
        print(f"Registros recebidos: {sync['records_received']}")
        print(f"Versão: {sync['catalog_version']}")
    except Exception as error:
        print(f"Não foi possível atualizar CISA: {error}")
        print("A análise continuará com a base local disponível.")

    print("\nAnalisando dependências do projeto...")

    report = engine.scan_project(args.project)

    print("\n========== RELATÓRIO HERMES ==========")
    print(f"Projeto: {report['project']}")
    print(f"Dependências verificadas: {report['dependencies_checked']}")
    print(f"Vulnerabilidades: {report['vulnerabilities_found']}")
    print(f"Prioridade CISA KEV: {report['kev_findings']}")

    for finding in report["findings"]:
        print("\n--------------------------------------")
        print(f"Biblioteca: {finding['package_name']}")
        print(f"Versão: {finding['package_version']}")
        print(f"ID: {finding['vulnerability_id']}")
        print(f"Resumo: {finding['summary']}")
        print(f"Prioridade: {finding['priority']}")
        print(f"Referências: {', '.join(finding['references'])}")

    for error in report["errors"]:
        print(
            f"\nFalha ao consultar {error['package']}: "
            f"{error['error']}"
        )

    for warning in report["unsupported_manifests"]:
        print(f"\nAviso: {warning}")

    print("\nBanco local:", report["database"])


if __name__ == "__main__":
    main()
