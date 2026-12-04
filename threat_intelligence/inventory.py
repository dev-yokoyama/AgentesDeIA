import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path


def python_dependencies(root):
    results = []
    path = root / "requirements.txt"

    if not path.exists():
        return results

    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()

        if not line or line.startswith("#"):
            continue

        match = re.match(
            r"^([A-Za-z0-9_.-]+)(?:\[[^]]+\])?==([A-Za-z0-9_.+-]+)$",
            line
        )

        if match:
            results.append({
                "name": match.group(1),
                "version": match.group(2),
                "ecosystem": "PyPI"
            })

    return results


def npm_dependencies(root):
    results = []
    path = root / "package-lock.json"

    if not path.exists():
        return results

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return results

    packages = data.get("packages", {})

    for package_path, info in packages.items():
        if not package_path.startswith("node_modules/"):
            continue

        name = info.get("name")

        if not name:
            name = package_path.split("node_modules/")[-1]

        version = info.get("version")

        if name and version:
            results.append({
                "name": name,
                "version": version,
                "ecosystem": "npm"
            })

    # Compatibilidade com package-lock antigo
    if not packages:
        def walk(dependencies):
            for name, info in dependencies.items():
                version = info.get("version")

                if version:
                    results.append({
                        "name": name,
                        "version": version,
                        "ecosystem": "npm"
                    })

                walk(info.get("dependencies", {}))

        walk(data.get("dependencies", {}))

    unique = {
        (item["name"], item["version"], item["ecosystem"]): item
        for item in results
    }

    return list(unique.values())


def maven_dependencies(root):
    results = []
    path = root / "pom.xml"

    if not path.exists():
        return results

    try:
        tree = ET.parse(path)
        project = tree.getroot()
    except (ET.ParseError, OSError):
        return results

    namespace = ""

    if project.tag.startswith("{"):
        namespace = project.tag.split("}")[0] + "}"

    dependencies = project.find(namespace + "dependencies")

    if dependencies is None:
        return results

    for dependency in dependencies.findall(namespace + "dependency"):
        group = dependency.findtext(namespace + "groupId")
        artifact = dependency.findtext(namespace + "artifactId")
        version = dependency.findtext(namespace + "version")

        if not group or not artifact or not version:
            continue

        if "${" in version or version.startswith("[") or version.startswith("("):
            continue

        results.append({
            "name": f"{group}:{artifact}",
            "version": version.strip(),
            "ecosystem": "Maven"
        })

    return results


def inventory_project(project_path):
    root = Path(project_path).expanduser().resolve()

    if not root.is_dir():
        raise FileNotFoundError(root)

    dependencies = []
    dependencies.extend(python_dependencies(root))
    dependencies.extend(npm_dependencies(root))
    dependencies.extend(maven_dependencies(root))

    unique = {
        (d["ecosystem"], d["name"], d["version"]): d
        for d in dependencies
    }

    return list(unique.values())



def discover_dependencies(project_path):
    """
    API de compatibilidade usada pelos testes e outros componentes.
    Retorna (dependencias, avisos).
    """
    root = Path(project_path).expanduser().resolve()

    if not root.is_dir():
        raise ValueError(f"Projeto inválido: {root}")

    warnings = []
    dependencies = inventory_project(root)

    if not dependencies:
        warnings.append(
            "Nenhuma dependência compatível foi encontrada "
            "nos manifestos suportados."
        )

    return dependencies, warnings
