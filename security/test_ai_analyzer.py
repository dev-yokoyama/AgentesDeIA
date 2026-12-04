
from security.code_analyzer import CodeAnalyzer
from security.ai_security_analyzer import AISecurityAnalyzer

file_path = input("Caminho do arquivo: ").strip()

static_analyzer = CodeAnalyzer()
ai_analyzer = AISecurityAnalyzer()

findings = static_analyzer.analyze_file(file_path)

print("\nPossíveis problemas encontrados:")
print(findings)

print("\nConsultando a IA local...\n")

try:
    report = ai_analyzer.analyze(file_path, findings)
    print("\nRELATÓRIO DA IA")
    print("=" * 50)
    print(report)

except Exception as error:
    print("Erro na análise:", error)
