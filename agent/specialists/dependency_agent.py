from threat_intelligence.engine import ThreatIntelligenceEngine


class DependencyAgent:
    name = "Dependency Intelligence Agent"

    def __init__(self):
        self.engine = ThreatIntelligenceEngine()

    def analyze_project(self, project_path):
        kev_updated = False
        kev_update_error = None

        try:
            self.engine.update_kev()
            kev_updated = True
        except Exception as error:
            kev_update_error = str(error)

        result = self.engine.analyze_dependencies(project_path)

        findings = []

        for item in result["findings"]:
            findings.append({
                "rule_id": "DEP001",
                "severity": "HIGH" if item["is_kev"] else "MEDIUM",
                "title": "Dependência com vulnerabilidade conhecida",
                "description": item["summary"] or (
                    "A dependência possui uma vulnerabilidade registrada no OSV."
                ),
                "package": item["package"],
                "version": item["version"],
                "ecosystem": item["ecosystem"],
                "vulnerability_id": item["vulnerability_id"],
                "is_kev": item["is_kev"],
                "references": item["references"]
            })

        return {
            "agent": self.name,
            "dependencies_checked": result["dependencies_checked"],
            "kev_updated": kev_updated,
            "kev_update_error": kev_update_error,
            "total": len(findings),
            "findings": findings,
            "warning": (
                "A consulta depende de conexão com a internet e das versões "
                "declaradas nos manifestos."
            )
        }
