from pathlib import Path
import os

WORKSPACE = Path.home() / "Downloads"

IGNORED_DIRS = {
    ".git", ".venv", "venv", "__pycache__", "node_modules",
    "target", "build", "dist", ".idea", ".gradle",
    ".pytest_cache", ".mypy_cache", ".next",
    "textmate-plugin", "plugins", "resources",
    "app.asar.unpacked", "site-packages"
}

PROJECT_MARKERS = {
    "pom.xml": "java-maven",
    "build.gradle": "java-gradle",
    "build.gradle.kts": "kotlin-gradle",
    "package.json": "javascript",
    "pyproject.toml": "python",
    "requirements.txt": "python",
    "go.mod": "go",
    "Cargo.toml": "rust",
    "composer.json": "php"
}

def discover_projects(workspace=WORKSPACE, max_depth=7):
    root = Path(workspace).expanduser().resolve()
    projects = []
    visited = set()

    if not root.is_dir():
        return projects

    for current, dirs, files in os.walk(root, followlinks=False):
        current_path = Path(current)

        try:
            depth = len(current_path.relative_to(root).parts)
        except ValueError:
            dirs[:] = []
            continue

        dirs[:] = sorted(
            d for d in dirs
            if d not in IGNORED_DIRS
            and not (current_path / d).is_symlink()
        )

        if depth > max_depth:
            dirs[:] = []
            continue

        markers = [f for f in files if f in PROJECT_MARKERS]

        if not markers:
            continue

        resolved = current_path.resolve()

        if resolved in visited:
            dirs[:] = []
            continue

        visited.add(resolved)

        languages = sorted({PROJECT_MARKERS[m] for m in markers})

        projects.append({
            "name": current_path.name,
            "path": str(resolved),
            "languages": languages,
            "markers": sorted(markers)
        })

    return sorted(projects, key=lambda p: p["name"].lower())


def resolve_project(project_name_or_path, workspace=WORKSPACE):
    candidate = Path(project_name_or_path).expanduser()

    if candidate.is_dir():
        return candidate.resolve()

    root = Path(workspace).expanduser().resolve()

    if not root.is_dir():
        return None

    projects = discover_projects(root)

    matches = [
        Path(p["path"])
        for p in projects
        if p["name"].lower() == str(project_name_or_path).lower()
    ]

    if len(matches) == 1:
        return matches[0]

    if len(matches) > 1:
        raise ValueError(
            "Existem vários projetos com esse nome. Informe o caminho completo: "
            + ", ".join(str(p) for p in matches)
        )

    return None
