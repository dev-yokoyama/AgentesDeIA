
from security.file_watcher import ProjectFileWatcher
from security.code_analyzer import CodeAnalyzer


analyzer = CodeAnalyzer()


def on_file_change(event_type, file_path):

    print("\n" + "=" * 50)
    print("ALTERAÇÃO DETECTADA")
    print("Evento:", event_type)
    print("Arquivo:", file_path)

    if event_type == "deleted":
        print("Arquivo excluído. Análise ignorada.")
        return

    print("\nIniciando análise de segurança...")

    try:
        findings = analyzer.analyze_file(file_path)

        if not findings:
            print("Nenhum padrão identificado pelas regras atuais.")
            return

        print(f"\n{len(findings)} possível(is) problema(s):")

        for finding in findings:
            print("\nProblema:", finding["name"])
            print("Regra:", finding["rule_id"])
            print("Gravidade:", finding["severity"])
            print("Linha:", finding["line"])
            print("Descrição:", finding["description"])

    except Exception as error:
        print("Erro durante a análise:", error)


project_path = input("Caminho do projeto: ").strip()

watcher = ProjectFileWatcher(on_file_change)

try:
    watcher.start(project_path)

    print("\nMonitoramento e análise automática iniciados!")
    print("Modifique e salve um arquivo para testar.")
    print("CTRL+C para encerrar.")

    import time

    while True:
        time.sleep(1)

except KeyboardInterrupt:
    print("\nEncerrando...")

finally:
    watcher.stop()
