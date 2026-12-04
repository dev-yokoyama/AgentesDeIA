import argparse
import json
from agent.advanced.security_agent import SecurityAgent
from agent.advanced.testing_agent import TestingAgent

def main():
    parser = argparse.ArgumentParser(description="Hermes advanced Security and Testing agents")
    parser.add_argument("project", help="Project directory to analyze")
    args = parser.parse_args()

    security = SecurityAgent().analyze(args.project)
    testing = TestingAgent().analyze(args.project)

    result = {
        "project": args.project,
        "agents": {
            "security": security,
            "testing": testing,
        },
        "total_findings": (
            security["findings_count"] + testing["findings_count"]
        ),
        "read_only": True,
    }

    print(json.dumps(result, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
