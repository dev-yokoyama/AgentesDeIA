
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import threading
import time


IGNORED_DIRS = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    "node_modules",
    "target",
    "build",
    "dist"
}

ALLOWED_EXTENSIONS = {
    ".java",
    ".py",
    ".sql",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".xml",
    ".yml",
    ".yaml",
    ".json",
    ".properties",
    ".html",
    ".css"
}


class ProjectEventHandler(FileSystemEventHandler):

    def __init__(self, callback):
        super().__init__()
        self.callback = callback
        self.pending = {}
        self.lock = threading.Lock()

    def should_ignore(self, path):
        file_path = Path(path)

        if any(part in IGNORED_DIRS for part in file_path.parts):
            return True

        if file_path.suffix.lower() not in ALLOWED_EXTENSIONS:
            return True

        return False

    def process_event(self, event_type, path):

        if self.should_ignore(path):
            return

        self.callback(event_type, str(path))

    def on_modified(self, event):
        if not event.is_directory:
            self.process_event("modified", event.src_path)

    def on_created(self, event):
        if not event.is_directory:
            self.process_event("created", event.src_path)

    def on_deleted(self, event):
        if not event.is_directory:
            self.process_event("deleted", event.src_path)

    def on_moved(self, event):
        if not event.is_directory:
            if not self.should_ignore(event.src_path):
                self.process_event("deleted", event.src_path)

            if not self.should_ignore(event.dest_path):
                self.process_event("created", event.dest_path)


class ProjectFileWatcher:

    def __init__(self, callback):
        self.callback = callback
        self.observer = Observer()

    def start(self, project_path):

        path = Path(project_path).expanduser().resolve()

        if not path.exists() or not path.is_dir():
            raise ValueError("A pasta do projeto não existe.")

        handler = ProjectEventHandler(self.callback)

        self.observer.schedule(
            handler,
            str(path),
            recursive=True
        )

        self.observer.start()

    def stop(self):

        if self.observer.is_alive():
            self.observer.stop()
            self.observer.join()
