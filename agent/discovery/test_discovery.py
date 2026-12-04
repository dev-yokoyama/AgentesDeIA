
from agent.discovery.project_discovery import ProjectDiscovery


discovery = ProjectDiscovery(
    workspace="/home/pedro/Downloads"
)

try:
    projects = discovery.print_projects()

    print("\nDescoberta finalizada.")

except Exception as error:
    print("Erro na descoberta:", error)
