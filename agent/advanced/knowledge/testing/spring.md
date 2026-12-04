# Testes com Spring Boot

ASSUNTO: Spring Boot, Spring Boot Test, MockMvc, integration tests
REFERENCIA: Spring Boot Testing
URL: https://docs.spring.io/spring-boot/reference/testing/

A estratégia de testes deve considerar a fronteira que está sendo validada.

Testes unitários:
Verificam classes isoladamente, normalmente sem iniciar o contexto Spring.

Testes de integração:
Verificam a colaboração entre componentes reais, como serviços e repositórios.

Testes web:
Podem validar endpoints, códigos HTTP, validação e serialização.

Pontos importantes:
- Verificar respostas HTTP e conteúdo relevante.
- Testar validações e exceções.
- Testar permissões de endpoints protegidos.
- Verificar persistência quando necessário.
- Evitar iniciar todo o contexto Spring em testes simples sem necessidade.

A anotação utilizada não garante, sozinha, a qualidade do teste.
