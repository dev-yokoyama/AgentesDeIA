from PySide6.QtCore import QThread, Signal

from agent.orchestrator import HermesOrchestrator


class OrchestratorWorker(QThread):
    result_ready = Signal(dict)
    error_occurred = Signal(str)

    def __init__(self, project_path):
        super().__init__()
        self.project_path = project_path
        self.orchestrator = HermesOrchestrator()

    def run(self):
        try:
            result = self.orchestrator.analyze_project(
                self.project_path
            )
            self.result_ready.emit(result)
        except Exception as error:
            self.error_occurred.emit(str(error))
