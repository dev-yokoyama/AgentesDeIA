from PySide6.QtCore import QThread, Signal

from agent.specialists.security_agent import SecurityAgent


class SecurityAnalysisWorker(QThread):

    result_ready = Signal(dict)
    error_occurred = Signal(str)

    def __init__(self, project_path):
        super().__init__()
        self.project_path = project_path

    def run(self):
        try:
            agent = SecurityAgent()
            result = agent.analyze_project(self.project_path)
            self.result_ready.emit(result)
        except Exception as error:
            self.error_occurred.emit(str(error))
