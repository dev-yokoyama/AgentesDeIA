
import ollama


class AIEngine:

    def __init__(self, model="llama3.2:1b"):
        self.model = model

    def generate_response(self, messages):
        response = ollama.chat(
            model=self.model,
            messages=messages
        )

        return response.message.content
