import json
import ollama


class AIReviewAgent:
    def __init__(self, model="llama3.2:1b"):
        self.model = model

    @staticmethod
    def _prepare_findings(result, limit=10):
        prepared = []

        for finding in result.get("findings", [])[:limit]:
            references = []

            for reference in finding.get("knowledge_references", [])[:2]:
                references.append({
                    "title": reference.get("title", ""),
                    "file": reference.get("file", ""),
                    "content": reference.get("content", "")[:700],
                })

            # Não enviar evidências brutas, código-fonte ou valores de segredos.
            prepared.append({
                "rule_id": finding.get("rule_id"),
                "title": finding.get("title"),
                "severity": finding.get("severity"),
                "file": finding.get("file"),
                "line": finding.get("line"),
                "description": finding.get("description"),
                "recommendation": finding.get("recommendation"),
                "confidence": finding.get("confidence"),
                "knowledge_references": references,
            })

        return prepared

    def build_prompt(self, security_result, testing_result):
        security = self._prepare_findings(security_result)
        testing = self._prepare_findings(testing_result)

        payload = {
            "security_findings": security,
            "testing_findings": testing,
            "security_files_scanned": security_result.get("files_scanned", 0),
            "testing_source_files": testing_result.get("source_files", 0),
            "testing_files": testing_result.get("test_files", 0),
            "testing_metrics": testing_result.get("metrics", {}),
        }

        return [
            {
                "role": "system",
                "content": """
Você é o AI Review do Hermes, um assistente defensivo de engenharia de software.

Analise somente os achados e as referências técnicas fornecidas.

REGRAS OBRIGATÓRIAS:
1. Não invente vulnerabilidades, arquivos, linhas ou evidências.
2. Não transforme uma suspeita estática em vulnerabilidade confirmada.
3. Diferencie claramente evidência, hipótese e recomendação.
4. Se um achado exigir revisão humana, diga isso.
5. Se não houver achados, explique que ausência de detecção não comprova segurança.
6. Não afirme que testes foram executados. O Hermes não os executou.
7. Não considere cobertura como prova de qualidade.
8. Utilize as referências fornecidas quando forem relevantes.
9. Não recomende desativar controles de segurança.
10. Não proponha alterações automáticas nos arquivos.

RESPONDA EM PORTUGUÊS.

FORMATO:
# Revisão do Hermes

## 1. Resumo
Explique o resultado geral sem exagerar conclusões.

## 2. Segurança
Explique os achados, seus riscos potenciais e o que precisa ser validado.
Se não houver achados, informe a limitação.

## 3. Qualidade dos testes
Explique os problemas encontrados e os cenários que merecem atenção.
Não afirme que um teste é inútil apenas pela ausência de uma palavra-chave.

## 4. Recomendações prioritárias
Liste ações concretas, ordenadas por prioridade.

## 5. Limitações
Informe o que não foi possível confirmar.
""".strip(),
            },
            {
                "role": "user",
                "content": json.dumps(
                    payload,
                    ensure_ascii=False,
                    indent=2
                ),
            },
        ]

    def review(self, security_result, testing_result):
        try:
            messages = self.build_prompt(
                security_result,
                testing_result
            )

            response = ollama.chat(
                model=self.model,
                messages=messages,
                options={
                    "temperature": 0.2,
                    "num_predict": 450,
                    "num_ctx": 2048,
                },
            )

            message = getattr(response, "message", None)

            if message is None and isinstance(response, dict):
                message = response.get("message", {})

            content = (
                getattr(message, "content", None)
                if not isinstance(message, dict)
                else message.get("content")
            )

            if not content:
                raise RuntimeError("O modelo não retornou conteúdo.")

            return {
                "status": "completed",
                "model": self.model,
                "review": content.strip(),
                "notice": (
                    "Revisão consultiva baseada nos resultados estáticos. "
                    "Não substitui validação humana."
                ),
            }

        except Exception as error:
            return {
                "status": "unavailable",
                "model": self.model,
                "review": (
                    "A revisão por IA não foi concluída. "
                    "Os resultados dos scanners continuam disponíveis."
                ),
                "error": str(error)[:500],
            }
