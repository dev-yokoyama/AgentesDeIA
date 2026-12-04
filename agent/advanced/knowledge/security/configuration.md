# Configuração segura de aplicações

ASSUNTO: CORS, TLS, debug, configuração, produção
REFERENCIA: OWASP Cheat Sheet Series
URL: https://cheatsheetseries.owasp.org/

Configurações devem ser revisadas conforme o ambiente.

Pontos de atenção:
- Não habilitar debug em produção.
- Restringir origens CORS aos domínios necessários.
- Manter validação de certificados TLS.
- Evitar consoles administrativos expostos.
- Não revelar stack traces a usuários finais.
- Não utilizar permissões excessivas.
- Proteger endpoints administrativos.

Uma configuração isolada não prova vulnerabilidade.
O contexto de implantação, autenticação e exposição do serviço deve ser considerado.
