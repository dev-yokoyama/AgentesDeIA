from pathlib import Path

from agent.discovery.project_discovery import resolve_project
from agent.specialists.security_agent import SecurityAgent
from agent.specialists.architecture_agent import ArchitectureAgent
from agent.specialists.code_quality_agent import CodeQualityAgent
from agent.specialists.dependency_agent import DependencyAgent
from security.owasp_analyzer import OwaspAnalyzer
from testing.testing_agent import TestingAgent
from reports.repository import ReportRepository


class HermesOrchestrator:

    def __init__(self):
        self.agents = {
            "security": SecurityAgent(),
            "architecture": ArchitectureAgent(),
            "quality": CodeQualityAgent(),
            "testing": TestingAgent(),
            "owasp": OwaspAnalyzer(),
            "dependencies": DependencyAgent()
        }

        self.repository = ReportRepository()

    def analyze_project(self, project_name_or_path):
        project = resolve_project(project_name_or_path)

        if project is None:
            candidate = Path(str(project_name_or_path)).expanduser()
            if candidate.is_dir():
                project = candidate.resolve()

        if project is None or not Path(project).is_dir():
            message = f"Projeto não encontrado: {project_name_or_path}"

            return {
                "project": str(project_name_or_path),
                "project_path": str(project_name_or_path),
                "agents": {},
                "security": None,
                "architecture": None,
                "completed_agents": [],
                "errors": [
                    {"agent": "security", "error": message},
                    {"agent": "architecture", "error": message}
                ],
                "success": False,
                "total_findings": 0,
                "report_id": None
            }

        project = Path(project).resolve()

        results = {
            "project": project.name,
            "project_path": str(project),
            "agents": {},
            "completed_agents": [],
            "errors": []
        }

        for name, agent in self.agents.items():
            try:
                agent_result = agent.analyze_project(project)

                results["agents"][name] = agent_result

                display_names = {
                    "security": "Security Agent",
                    "architecture": "Architecture Agent",
                    "quality": "Code Quality Agent",
                    "testing": "Testing Agent",
                    "owasp": "OWASP Agent",
                    "dependencies": "Dependency Agent"
                }

                results["completed_agents"].append(
                    display_names.get(name, name)
                )

            except Exception as error:
                results["errors"].append({
                    "agent": name,
                    "error": str(error)
                })

        # Compatibilidade com consumidores antigos.
        results["security"] = results["agents"].get("security")
        results["architecture"] = results["agents"].get("architecture")

        results["success"] = (
            len(results["completed_agents"]) > 0
            and len(results["errors"]) == 0
        )

        results["total_findings"] = sum(
            result.get("total", 0)
            for result in results["agents"].values()
        )

        results["report_id"] = self.repository.save(
            project, results
        )

        return results
