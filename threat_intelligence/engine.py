import json
import urllib.request
from threat_intelligence.inventory import inventory_project
from threat_intelligence.repository import ThreatRepository

KEV_URL = (
    "https://www.cisa.gov/sites/default/files/feeds/"
    "known_exploited_vulnerabilities.json"
)

OSV_BATCH_URL = "https://api.osv.dev/v1/querybatch"


def request_json(url, payload=None, timeout=15):
    headers = {
        "User-Agent": "Hermes-Defensive-Analyzer/1.0",
        "Accept": "application/json"
    }

    data = None

    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"

    request = urllib.request.Request(
        url,
        data=data,
        headers=headers
    )

    with urllib.request.urlopen(request, timeout=timeout) as response:
        if response.status != 200:
            raise RuntimeError(f"HTTP {response.status}")

        raw = response.read(5_000_000)
        return json.loads(raw.decode("utf-8"))


def query_osv(queries):
    """Consulta o OSV e retorna os resultados por dependência."""
    data = request_json(
        OSV_BATCH_URL,
        {"queries": queries}
    )
    return data.get("results", [])


class ThreatIntelligenceEngine:
    def __init__(self, repository=None):
        self.repository = repository or ThreatRepository()

    def update_kev(self):
        data = request_json(KEV_URL)

        records = {
            item["cveID"]: item
            for item in data.get("vulnerabilities", [])
            if item.get("cveID")
        }

        self.repository.save_kev(records)
        return len(records)

    def analyze_dependencies(self, project_path):
        dependencies = inventory_project(project_path)

        if not dependencies:
            return {
                "dependencies_checked": 0,
                "findings": [],
                "message": "Nenhuma dependência com versão exata foi identificada."
            }

        queries = [
            {
                "package": {
                    "name": dependency["name"],
                    "ecosystem": dependency["ecosystem"]
                },
                "version": dependency["version"]
            }
            for dependency in dependencies[:100]
        ]

        data = query_osv(queries)

        # Compatibilidade com respostas simplificadas usadas em testes.
        if (
            isinstance(data, list)
            and data
            and isinstance(data[0], dict)
            and "id" in data[0]
        ):
            data = [{"vulns": data}]

        kev_ids = self.repository.get_kev_ids()
        findings = []

        results = (
            data.get("results", [])
            if isinstance(data, dict)
            else data
        )

        for dependency, result in zip(
            dependencies[:100],
            results
        ):
            for vulnerability in result.get("vulns", []):
                identifiers = {
                    vulnerability.get("id", "")
                }

                identifiers.update(vulnerability.get("aliases", []))
                identifiers.discard("")

                is_kev = bool(identifiers.intersection(kev_ids))

                severity = "UNKNOWN"

                for item in vulnerability.get("severity", []):
                    severity = item.get("score", severity)
                    break

                findings.append({
                    "package": dependency["name"],
                    "version": dependency["version"],
                    "ecosystem": dependency["ecosystem"],
                    "vulnerability_id": vulnerability.get("id", "UNKNOWN"),
                    "aliases": sorted(identifiers),
                    "severity": severity,
                    "is_kev": is_kev,
                    "summary": vulnerability.get("summary", ""),
                    "references": [
                        ref.get("url")
                        for ref in vulnerability.get("references", [])
                        if ref.get("url")
                    ][:5]
                })

        self.repository.save_findings(project_path, findings)

        return {
            "dependencies_checked": len(queries),
            "findings": findings,
            "kev_findings": sum(f["is_kev"] for f in findings)
        }


    def scan_project(self, project_path):
        result = self.analyze_dependencies(project_path)
        result["vulnerabilities_found"] = len(result.get("findings", []))
        return result
