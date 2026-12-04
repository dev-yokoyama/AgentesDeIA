# Pytest e testes Python

ASSUNTO: Python, pytest, fixtures, parametrização, assertions
REFERENCIA: pytest documentation
URL: https://docs.pytest.org/en/stable/

Use assert para verificar resultados observáveis.
Fixtures preparam dados e dependências de teste.
Parametrização permite verificar diversos cenários com o mesmo teste.

Exemplo:
@pytest.mark.parametrize(
    "value, expected",
    [(2, 4), (3, 6), (0, 0)]
)
def test_double(value, expected):
    assert double(value) == expected

Utilize pytest.raises para verificar exceções esperadas.
Use tmp_path para arquivos temporários.
Use monkeypatch para substituir dependências em cenários controlados.

Não execute testes de projetos desconhecidos automaticamente.
A execução pode iniciar código arbitrário do próprio projeto.
