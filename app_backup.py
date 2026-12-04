
import sys
import ollama

from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QLabel,
    QVBoxLayout,
    QHBoxLayout,
    QTextEdit,
    QLineEdit,
    QPushButton
)

from PySide6.QtCore import Qt


class AssistenteIA(QWidget):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Meu Assistente IA")
        self.resize(450, 550)

        self.model = "llama3.2:1b"

        self.messages = [
            {
                "role": "system",
                "content": "Você é um assistente útil, educado e responde em português."
            }
        ]

        self.setStyleSheet("""
            QWidget {
                background-color: #111827;
                color: white;
                font-family: Arial;
            }

            QLabel {
                font-size: 20px;
                font-weight: bold;
            }

            QTextEdit {
                background-color: #1f2937;
                border: 1px solid #374151;
                border-radius: 10px;
                padding: 10px;
                font-size: 14px;
            }

            QLineEdit {
                background-color: #1f2937;
                border: 1px solid #374151;
                border-radius: 8px;
                padding: 12px;
                color: white;
            }

            QPushButton {
                background-color: #7c3aed;
                border: none;
                border-radius: 8px;
                padding: 12px;
                color: white;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #6d28d9;
            }
        """)

        layout = QVBoxLayout()

        titulo = QLabel("🤖 Meu Assistente IA")
        titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.chat = QTextEdit()
        self.chat.setReadOnly(True)

        self.chat.append(
            "Assistente: Olá! Estou funcionando localmente. Como posso ajudar?"
        )

        self.campo = QLineEdit()
        self.campo.setPlaceholderText("Digite sua mensagem...")

        self.botao = QPushButton("Enviar")

        linha = QHBoxLayout()
        linha.addWidget(self.campo)
        linha.addWidget(self.botao)

        layout.addWidget(titulo)
        layout.addWidget(self.chat)
        layout.addLayout(linha)

        self.setLayout(layout)

        self.botao.clicked.connect(self.enviar_mensagem)
        self.campo.returnPressed.connect(self.enviar_mensagem)

    def enviar_mensagem(self):

        pergunta = self.campo.text().strip()

        if not pergunta:
            return

        self.campo.clear()

        self.chat.append(f"\nVocê: {pergunta}")

        self.messages.append({
            "role": "user",
            "content": pergunta
        })

        self.botao.setEnabled(False)
        self.botao.setText("Pensando...")

        QApplication.processEvents()

        try:
            resposta = ollama.chat(
                model=self.model,
                messages=self.messages
            )

            texto = resposta.message.content

            self.chat.append(f"\nAssistente: {texto}")

            self.messages.append({
                "role": "assistant",
                "content": texto
            })

        except Exception as erro:

            self.chat.append(
                f"\nErro ao conversar com a IA: {erro}"
            )

            self.messages.pop()

        finally:
            self.botao.setEnabled(True)
            self.botao.setText("Enviar")


app = QApplication(sys.argv)

janela = AssistenteIA()
janela.show()

sys.exit(app.exec())
