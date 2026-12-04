# Qualidade e estratégia de testes

ASSUNTO: test quality, regression, edge cases, coverage, assertions
REFERENCIA: Google Testing Blog
URL: https://testing.googleblog.com/

A quantidade de testes não mede sozinha a qualidade.
Cobertura indica quais partes foram executadas, não se os resultados foram verificados corretamente.

Uma boa estratégia considera:
- Caminho esperado.
- Entradas inválidas.
- Valores nulos e vazios.
- Limites numéricos.
- Falhas de dependências.
- Exceções esperadas.
- Regressões de defeitos corrigidos.
- Isolamento e repetibilidade.
- Clareza das verificações.

Um teste pode executar uma linha sem detectar um resultado incorreto.
Avalie se as assertions realmente verificam o contrato esperado.

Evite testar detalhes privados sem necessidade.
Prefira comportamentos observáveis e resultados relevantes.
