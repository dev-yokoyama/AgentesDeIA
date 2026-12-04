import json
from urllib.request import Request, urlopen


CISA_KEV_URL = (
    "https://www.cisa.gov/sites/default/files/feeds/"
    "known_exploited_vulnerabilities.json"
)

OSV_QUERY_URL = "https://api.osv.dev/v1/query"


def fetch_json(url):
    request = Request(
        url,
        headers={
            "User-Agent": "Hermes-Security-Research/1.0",
            "Accept": "application/json",
        },
    )

    with urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def post_json(url, payload):
    body = json.dumps(payload).encode("utf-8")

    request = Request(
        url,
        data=body,
        headers={
            "User-Agent": "Hermes-Security-Research/1.0",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        method="POST",
    )

    with urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def fetch_cisa_kev():
    return fetch_json(CISA_KEV_URL)


def query_osv(package_name, ecosystem, version):
    payload = {
        "package": {
            "name": package_name,
            "ecosystem": ecosystem,
        },
        "version": version,
    }

    result = post_json(OSV_QUERY_URL, payload)
    return result.get("vulns", [])
