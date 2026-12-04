# SQL Injection e consultas parametrizadas

ASSUNTO: SQL, JDBC, SQL Injection, consultas parametrizadas
REFERENCIA: OWASP SQL Injection Prevention Cheat Sheet
URL: https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html

Uma consulta segura separa a estrutura SQL dos valores fornecidos pelo usuário.
Utilize parâmetros vinculados pelo driver do banco de dados.

Java JDBC:
PreparedStatement statement = connection.prepareStatement(
    "SELECT id, name FROM users WHERE email = ?"
);
statement.setString(1, email);

Python:
cursor.execute(
    "SELECT id, name FROM users WHERE email = ?",
    (email,)
)

Não construa valores SQL concatenando entradas externas.
Identificadores como nomes de tabelas e colunas geralmente não aceitam parâmetros.
Quando forem dinâmicos, utilize uma lista permitida de identificadores fixos.

Validação de entrada complementa a parametrização, mas não a substitui.
Também avalie as permissões da conta utilizada pela aplicação.
