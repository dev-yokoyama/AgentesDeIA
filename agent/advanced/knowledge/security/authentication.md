# Autenticação e autorização

ASSUNTO: autenticação, autorização, JWT, sessão, roles, permissions
REFERENCIA: OWASP Cheat Sheet Series
URL: https://cheatsheetseries.owasp.org/

Autenticação verifica a identidade de quem acessa o sistema.
Autorização verifica se essa identidade pode realizar determinada operação.

Pontos de revisão:
- Verificar autorização no servidor em cada operação protegida.
- Não confiar em permissões enviadas pelo frontend.
- Aplicar menor privilégio.
- Verificar assinatura, emissor, audiência e expiração de tokens.
- Não armazenar senhas em texto puro.
- Utilizar mecanismos de hash de senha apropriados.
- Evitar exposição de tokens em logs e mensagens de erro.
- Revisar controles de sessão e encerramento de sessão.

Um usuário autenticado não deve automaticamente ter acesso a todos os recursos.
A existência de JWT não comprova que a autorização esteja correta.
