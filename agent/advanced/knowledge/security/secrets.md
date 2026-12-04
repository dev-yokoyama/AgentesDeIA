# Gestão de segredos

ASSUNTO: senha, password, API key, token, credenciais, secrets
REFERENCIA: OWASP Secrets Management Cheat Sheet
URL: https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html

Não mantenha credenciais reais diretamente no código-fonte.
Utilize mecanismos de gestão de segredos ou variáveis de ambiente protegidas.

Boas práticas:
- Não versionar arquivos com credenciais.
- Restringir quem pode consultar cada segredo.
- Separar credenciais de desenvolvimento e produção.
- Rotacionar credenciais quando houver exposição.
- Auditar o acesso a segredos.
- Não registrar senhas e tokens em logs.
- Não compartilhar valores secretos em relatórios.

Uma string que parece senha pode ser apenas dado de teste.
O scanner deve apresentar evidências sem revelar o valor encontrado.
A confirmação exige análise do contexto.
