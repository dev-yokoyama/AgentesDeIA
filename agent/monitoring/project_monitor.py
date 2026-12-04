
from pathlib import Path
from threading import Lock, Timer

from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

from agent.discovery.project_discovery import ProjectDiscovery


IGNORED_DIRS = {
    ".git", ".venv", "venv", "__pycache__",
    "node_modules", "target", "build", "dist",
    ".idea", ".gradle", ".pytest_cache"
}

ALLOWED_EXTENSIONS = {
    ".java", ".py", ".sql", ".js", ".jsx",
    ".ts", ".tsx", ".xml", ".yml", ".yaml",
    ".json", ".properties", ".html", ".css",
    ".gradle", ".kts", ".toml"
}

DEBOUNCE_SECONDS = 1.5


class ProjectEventHandler(FileSystemEventHandler):

    def __init__(self, callback, workspace):
        super().__init__()
        self.callback = callback
        self.workspace = Path(workspace).resolve()
        self.pending = {}
        self.lock = Lock()
        self.projects = []
        self.refresh_projects()

    def refresh_projects(self):
        discovery = ProjectDiscovery(str(self.workspace))
        self.projects = [
            Path(project["path"]).resolve()
            for project in discovery.discover()
        ]

    def is_inside_project(self, path):
        try:
            resolved = Path(path).resolve()
            return any(
                resolved == project or project in resolved.parents
                for project in self.projects
            )
        except (OSError, RuntimeError):
            return False

    def should_ignore(self, path):
        file_path = Path(path)

        if file_path.is_symlink():
            return True

        if any(part in IGNORED_DIRS for part in file_path.parts):
            return True

        if file_path.suffix.lower() not in ALLOWED_EXTENSIONS:
            return True

        if not self.is_inside_project(file_path):
            return True

        return False

    def schedule_event(self, event_type, path):
        if self.should_ignore(path):
            return

        path = str(Path(path).resolve())

        with self.lock:
            previous = self.pending.pop(path, None)

            if previous:
                previous.cancel()

            timer = Timer(
                DEBOUNCE_SECONDS,
                self.dispatch_event,
                args=(event_type, path)
            )

            timer.daemon = True
            self.pending[path] = timer
            timer.start()

    def dispatch_event(self, event_type, path):
        with self.lock:
            self.pending.pop(path, None)

        self.callback(event_type, path)

    def on_created(self, event):
        if not event.is_directory:
            self.schedule_event("created", event.src_path)

    def on_modified(self, event):
        if not event.is_directory:
            self.schedule_event("modified", event.src_path)

    def on_deleted(self, event):
        if not event.is_directory:
            self.schedule_event("deleted", event.src_path)

    def on_moved(self, event):
        if event.is_directory:
            return

        self.schedule_event("deleted", event.src_path)
        self.schedule_event("created", event.dest_path)

    def cancel_pending(self):
        with self.lock:
            for timer in self.pending.values():
                timer.cancel()

            self.pending.clear()


class ProjectMonitor:

    def __init__(self, callback, workspace="/home/pedro/Downloads"):
        self.workspace = Path(workspace).expanduser().resolve()
        self.callback = callback
        self.observer = None
        self.handler = None

    def start(self):
        if not self.workspace.is_dir():
            raise ValueError("Pasta de monitoramento não encontrada.")

        if self.observer and self.observer.is_alive():
            return

        self.handler = ProjectEventHandler(
            self.callback,
            self.workspace
        )

        self.observer = Observer()

        self.observer.schedule(
            self.handler,
            str(self.workspace),
            recursive=True
        )

        self.observer.start()

        print("Monitoramento iniciado.")
        print("Pasta:", self.workspace)
        print("Projetos identificados:", len(self.handler.projects))

    def stop(self):
        if self.observer and self.observer.is_alive():
            self.observer.stop()
            self.observer.join()

        if self.handler:
            self.handler.cancel_pending()

        self.observer = None
        self.handler = None
