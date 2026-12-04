
import time

from agent.monitoring.project_monitor import ProjectMonitor


def on_change(event_type, file_path):
    print("\n" + "=" * 55)
    print("ALTERAÇÃO DETECTADA")
    print("Evento:", event_type)
    print("Arquivo:", file_path)
    print("=" * 55)


monitor = ProjectMonitor(callback=on_change)

try:
    monitor.start()

    print("\nAgente aguardando alterações...")
    print("Pressione CTRL+C para encerrar.")

    while True:
        time.sleep(1)

except KeyboardInterrupt:
    print("\nEncerrando monitoramento...")

finally:
    monitor.stop()
    print("Monitoramento encerrado.")
