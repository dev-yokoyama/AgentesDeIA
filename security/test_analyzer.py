
from pathlib import Path
from security.code_analyzer import CodeAnalyzer

analyzer = CodeAnalyzer()

path = input("Caminho do arquivo ou projeto: ").strip()

target = Path(path).expanduser()

if target.is_dir():
    findings = analyzer.analyze_project(target)
else:
    findings = analyzer.analyze_file(target)

if not findings:
    print("\nNenhum padrão identificado pelas regras atuais.")
else:
    print(f"\nEncontrados {len(findings)} possíveis problemas:")

    for finding in findings:
        print("\n----------------------------")
        print("Arquivo:", finding["file"])
        print("Regra:", finding["rule_id"])
        print("Problema:", finding["name"])
        print("Gravidade:", finding["severity"])
        print("Linha:", finding["line"])
        print("Descrição:", finding["description"])
