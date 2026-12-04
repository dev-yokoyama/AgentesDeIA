
from PySide6.QtCore import QThread, Signal

from core.ai_engine import AIEngine


class AIWorker(QThread):

    response_ready = Signal(str)
    error_occurred = Signal(str)

    def __init__(self, messages):
        super().__init__()

        self.messages = messages
        self.engine = AIEngine()

    def run(self):
        try:
            response = self.engine.generate_response(
                self.messages
            )

            self.response_ready.emit(response)

        except Exception as error:
            self.error_occurred.emit(str(error))
