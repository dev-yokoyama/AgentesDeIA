# JUnit 5 e testes Java

ASSUNTO: Java, JUnit, assertions, parameterized tests
REFERENCIA: JUnit 5 User Guide
URL: https://junit.org/junit5/docs/current/user-guide/

Um teste deve verificar um comportamento observável.
O padrão Arrange, Act, Assert ajuda a organizar o cenário.

Arrange: preparar dados e dependências.
Act: executar o método ou operação.
Assert: verificar o resultado esperado.

Exemplo:
@Test
void shouldCalculateTotal() {
    Calculator calculator = new Calculator();

    int result = calculator.add(2, 3);

    assertEquals(5, result);
}

Use assertThrows para verificar exceções esperadas.
Testes parametrizados permitem executar o mesmo comportamento com diferentes entradas.
Teste também valores limite, dados inválidos e cenários de falha.

Não confunda executar um método com verificar seu comportamento.
Um teste sem uma verificação significativa pode não detectar regressões.
