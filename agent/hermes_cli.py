import argparse
import json

from agent.discovery.project_discovery import discover_projects
from agent.orchestrator import HermesOrchestrator

def main():
    parser = argparse.ArgumentParser(description="Hermes - Análise de projetos")
    parser.add_argument("project", nargs="?")
    parser.add_argument("--discover", action="store_true")

    args = parser.parse_args()

    if args.discover:
        print(json.dumps(discover_projects(), indent=2, ensure_ascii=False))
        return

    if not args.project:
        parser.error("Informe o nome ou caminho de um projeto.")

    result = HermesOrchestrator().analyze_project(args.project)

    print(json.dumps(result, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
