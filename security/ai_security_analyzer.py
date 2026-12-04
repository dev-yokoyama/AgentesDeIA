
from pathlib import Path
import ollama


class AISecurityAnalyzer:

    def __init__(self, model="llama3.2:1b"):
        self.model = model

    def analyze(self, file_path, findings):

        path = Path(file_path)

        if not path.is_file():
            raise ValueError("Arquivo não encontrado.")

        if path.stat().st_size > 1024 * 1024:
            raise ValueError("Arquivo maior que 1 MB.")

        code = path.read_text(
            encoding="utf-8",
            errors="replace"
        )

        findings_text = "\n".join(
            [
                f"- Regra: {item['rule_id']}\n"
                f"  Problema: {item['name']}\n"
                f"  Gravidade: {item['severity']}\n"
                f"  Linha: {item['line']}\n"
                f"  Descrição: {item['description']}"
                for item in findings
            ]
        )

        prompt = f"""
Você é um assistente de análise de segurança de software.

Analise o código e os possíveis problemas encontrados pelo analisador
estático.

Explique em português:

1. O que foi identificado.
2. Por que isso pode ser um problema.
3. Qual é o risco.
4. Como o desenvolvedor pode corrigir.
5. Mostre um exemplo seguro, quando possível.

Não execute código.
Não altere arquivos.
Não invente vulnerabilidades.
Se não houver evidência suficiente, informe isso.

RESULTADOS DO ANALISADOR:
{findings_text or "Nenhum padrão suspeito identificado."}

CÓDIGO:
{code}
"""

        response = ollama.chat(
            model=self.model,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return response.message.content


