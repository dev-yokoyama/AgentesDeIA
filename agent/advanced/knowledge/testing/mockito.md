# Mockito e isolamento de unidades

ASSUNTO: Mockito, mocks, stubs, verify, unit tests
REFERENCIA: Mockito
URL: https://site.mockito.org/

Mocks ajudam a isolar a unidade testada de dependências externas.

Pontos de revisão:
- Simular dependências externas quando necessário.
- Configurar respostas previsíveis.
- Verificar interações quando elas fazem parte do comportamento esperado.
- Evitar simular excessivamente a própria unidade testada.
- Não confundir teste unitário com teste de integração.
- Não verificar detalhes internos sem relevância para o contrato.

Um teste deve continuar útil mesmo que a implementação interna mude,
desde que o comportamento público permaneça igual.
