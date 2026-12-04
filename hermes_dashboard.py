import sys
from pathlib import Path

from PySide6.QtCore import QThread, Signal, Qt
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QComboBox,
    QTextEdit,
    QFileDialog,
    QMessageBox,
    QFrame,
    QProgressBar
)

from agent.discovery.project_discovery import discover_projects
from agent.orchestrator import HermesOrchestrator


class AnalysisWorker(QThread):
    finished_analysis = Signal(dict)
    failed = Signal(str)

    def __init__(self, project_path):
        super().__init__()
        self.project_path = project_path

    def run(self):
        try:
            orchestrator = HermesOrchestrator()
            result = orchestrator.analyze_project(self.project_path)
            self.finished_analysis.emit(result)
        except Exception as error:
            self.failed.emit(str(error))


class HermesDashboard(QMainWindow):

    def __init__(self):
        super().__init__()

        self.worker = None

        self.setWindowTitle("Hermes | AI Engineering Assistant")
        self.resize(1100, 760)
        self.setMinimumSize(850, 600)

        self.build_interface()
        self.load_projects()

    def build_interface(self):
        central = QWidget()
        self.setCentralWidget(central)

        root = QVBoxLayout(central)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(18)

        # Cabeçalho
        header = QHBoxLayout()

        brand = QVBoxLayout()

        title = QLabel("HERMES")
        title.setObjectName("brand")

        subtitle = QLabel("AI ENGINEERING ASSISTANT")
        subtitle.setObjectName("subtitle")

        brand.addWidget(title)
        brand.addWidget(subtitle)

        header.addLayout(brand)
        header.addStretch()

        self.status_label = QLabel("● SISTEMA PRONTO")
        self.status_label.setObjectName("status")

        header.addWidget(self.status_label)
        root.addLayout(header)

        # Introdução
        intro = QFrame()
        intro.setObjectName("hero")

        intro_layout = QVBoxLayout(intro)

        hero_title = QLabel("Análise inteligente de projetos")
        hero_title.setObjectName("hero_title")

        hero_description = QLabel(
            "Analise arquitetura, segurança, qualidade, dependências "
            "e testes com os agentes especializados do Hermes."
        )
        hero_description.setObjectName("description")
        hero_description.setWordWrap(True)

        intro_layout.addWidget(hero_title)
        intro_layout.addWidget(hero_description)

        root.addWidget(intro)

        # Seleção do projeto
        project_frame = QFrame()
        project_frame.setObjectName("panel")

        project_layout = QVBoxLayout(project_frame)

        project_title = QLabel("PROJETO PARA ANALISAR")
        project_title.setObjectName("section_title")

        project_row = QHBoxLayout()

        self.project_combo = QComboBox()
        self.project_combo.setMinimumHeight(44)

        self.refresh_button = QPushButton("Atualizar")
        self.refresh_button.clicked.connect(self.load_projects)

        self.folder_button = QPushButton("Escolher pasta")
        self.folder_button.clicked.connect(self.choose_folder)

        project_row.addWidget(self.project_combo, 1)
        project_row.addWidget(self.refresh_button)
        project_row.addWidget(self.folder_button)

        self.analyze_button = QPushButton("ANALISAR PROJETO")
        self.analyze_button.setObjectName("primary")
        self.analyze_button.setMinimumHeight(48)
        self.analyze_button.clicked.connect(self.start_analysis)

        project_layout.addWidget(project_title)
        project_layout.addLayout(project_row)
        project_layout.addWidget(self.analyze_button)

        root.addWidget(project_frame)

        # Agentes
        agents_frame = QFrame()
        agents_frame.setObjectName("panel")

        agents_layout = QVBoxLayout(agents_frame)

        agents_title = QLabel("AGENTES ESPECIALIZADOS")
        agents_title.setObjectName("section_title")

        agents_row = QHBoxLayout()

        self.agent_labels = {}

        agent_names = [
            ("security", "Security"),
            ("architecture", "Architecture"),
            ("quality", "Code Quality"),
            ("testing", "Testing"),
            ("owasp", "OWASP"),
            ("dependencies", "Dependencies")
        ]

        for key, name in agent_names:
            label = QLabel("○ " + name)
            label.setObjectName("agent_status")
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)

            self.agent_labels[key] = label
            agents_row.addWidget(label)

        agents_layout.addWidget(agents_title)
        agents_layout.addLayout(agents_row)

        root.addWidget(agents_frame)

        # Progresso
        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.hide()

        root.addWidget(self.progress)

        # Resultados
        results_frame = QFrame()
        results_frame.setObjectName("panel")

        results_layout = QVBoxLayout(results_frame)

        results_header = QHBoxLayout()

        results_title = QLabel("RESULTADOS DA ANÁLISE")
        results_title.setObjectName("section_title")

        self.findings_label = QLabel("Nenhuma análise executada")
        self.findings_label.setObjectName("status")

        results_header.addWidget(results_title)
        results_header.addStretch()
        results_header.addWidget(self.findings_label)

        self.results = QTextEdit()
        self.results.setReadOnly(True)
        self.results.setPlaceholderText(
            "Os resultados dos agentes aparecerão aqui."
        )

        results_layout.addLayout(results_header)
        results_layout.addWidget(self.results)

        root.addWidget(results_frame, 1)

        footer = QLabel(
            "HERMES • Análise estática e defensiva • "
            "Os projetos analisados não são modificados."
        )
        footer.setObjectName("footer")

        root.addWidget(footer)

        self.apply_styles()

    def apply_styles(self):
        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #0b1020;
                color: #e5e7eb;
                font-family: 'DejaVu Sans';
                font-size: 12px;
            }

            QLabel#brand {
                color: #a78bfa;
                font-size: 29px;
                font-weight: bold;
                letter-spacing: 3px;
            }

            QLabel#subtitle, QLabel#footer {
                color: #8490a8;
                font-size: 10px;
                letter-spacing: 1px;
            }

            QLabel#status {
                color: #a78bfa;
                font-weight: bold;
            }

            QFrame#hero, QFrame#panel {
                background-color: #151d32;
                border: 1px solid #29344f;
                border-radius: 12px;
            }

            QFrame#hero {
                background-color: #1a2040;
            }

            QLabel#hero_title {
                color: #ffffff;
                font-size: 22px;
                font-weight: bold;
            }

            QLabel#description {
                color: #aab4ca;
                font-size: 12px;
            }

            QLabel#section_title {
                color: #a78bfa;
                font-weight: bold;
                letter-spacing: 1px;
            }

            QLabel#agent_status {
                background-color: #202b43;
                color: #aab4ca;
                border: 1px solid #34415e;
                border-radius: 7px;
                padding: 12px 5px;
                font-size: 11px;
            }

            QComboBox, QTextEdit {
                background-color: #0e1729;
                color: #e5e7eb;
                border: 1px solid #34415e;
                border-radius: 7px;
                padding: 9px;
            }

            QPushButton {
                background-color: #26334f;
                color: #e5e7eb;
                border: 1px solid #3b4968;
                border-radius: 7px;
                padding: 11px 15px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #354467;
            }

            QPushButton#primary {
                background-color: #7655d9;
                border: none;
                color: white;
            }

            QPushButton#primary:hover {
                background-color: #8969ec;
            }

            QPushButton:disabled {
                background-color: #30394d;
                color: #8490a8;
            }

            QProgressBar {
                background-color: #202b43;
                border: none;
                border-radius: 4px;
                height: 7px;
                text-align: center;
            }

            QProgressBar::chunk {
                background-color: #9675f5;
                border-radius: 4px;
            }
        """)

    def load_projects(self):
        self.project_combo.clear()

        self.project_combo.addItem(
            "Selecione um projeto encontrado...",
            None
        )

        try:
            projects = discover_projects()

            for project in projects:
                if isinstance(project, dict):
                    path = (
                        project.get("path")
                        or project.get("project_path")
                        or project.get("root")
                    )

                    name = project.get("name")

                    if not path:
                        continue

                    path = str(path)
                    name = name or Path(path).name

                else:
                    path = str(project)
                    name = Path(path).name

                if Path(path).is_dir():
                    self.project_combo.addItem(
                        name,
                        path
                    )

            self.status_label.setText(
                f"● {self.project_combo.count() - 1} PROJETOS ENCONTRADOS"
            )

        except Exception as error:
            self.status_label.setText("● FALHA NA DESCOBERTA")
            QMessageBox.warning(
                self,
                "Descoberta de projetos",
                str(error)
            )

    def choose_folder(self):
        folder = QFileDialog.getExistingDirectory(
            self,
            "Escolher projeto"
        )

        if not folder:
            return

        name = Path(folder).name

        index = self.project_combo.findData(folder)

        if index < 0:
            self.project_combo.addItem(name, folder)
            index = self.project_combo.count() - 1

        self.project_combo.setCurrentIndex(index)

    def start_analysis(self):
        project_path = self.project_combo.currentData()

        if not project_path:
            QMessageBox.information(
                self,
                "Projeto necessário",
                "Selecione um projeto ou escolha uma pasta."
            )
            return

        self.analyze_button.setEnabled(False)
        self.refresh_button.setEnabled(False)
        self.folder_button.setEnabled(False)

        self.progress.show()
        self.status_label.setText("● ANALISANDO PROJETO...")
        self.findings_label.setText("Análise em andamento")

        self.results.clear()
        self.results.append(
            f"Iniciando análise de:\n{project_path}\n\n"
            "Os agentes estão trabalhando em segundo plano..."
        )

        for label in self.agent_labels.values():
            label.setText("◌ " + label.text().split(" ", 1)[-1])

        self.worker = AnalysisWorker(project_path)
        self.worker.finished_analysis.connect(self.show_results)
        self.worker.failed.connect(self.show_error)
        self.worker.finished.connect(self.worker_finished)
        self.worker.start()

    def show_results(self, result):
        self.results.clear()

        self.results.append(
            f"PROJETO: {result.get('project', 'Desconhecido')}"
        )
        self.results.append(
            f"CAMINHO: {result.get('project_path', '-')}"
        )
        self.results.append(
            f"TOTAL DE POSSÍVEIS PROBLEMAS: "
            f"{result.get('total_findings', 0)}"
        )

        completed = result.get("completed_agents", [])
        agents = result.get("agents", {})

        self.results.append("\n" + "=" * 65)
        self.results.append("RESULTADOS DOS AGENTES")
        self.results.append("=" * 65)

        names = {
            "security": "Security Agent",
            "architecture": "Architecture Agent",
            "quality": "Code Quality Agent",
            "testing": "Testing Agent",
            "owasp": "OWASP Analyzer",
            "dependencies": "Dependency Agent"
        }

        for key, label in self.agent_labels.items():
            if key in completed:
                label.setText("✓ " + names[key])
                label.setStyleSheet(
                    "color: #86efac; background-color: #17372e;"
                    "border: 1px solid #28644c; border-radius: 7px;"
                    "padding: 12px 5px;"
                )
            else:
                label.setText("✕ " + names[key])
                label.setStyleSheet(
                    "color: #fca5a5; background-color: #3b2029;"
                    "border: 1px solid #713444; border-radius: 7px;"
                    "padding: 12px 5px;"
                )

        for key, agent_result in agents.items():
            self.results.append(f"\n\n[{names.get(key, key)}]")

            findings = agent_result.get("findings", [])
            total = agent_result.get("total", len(findings))

            self.results.append(f"Problemas encontrados: {total}")

            if not findings:
                self.results.append("Nenhum achado pelas regras atuais.")
                continue

            for finding in findings:
                self.results.append("\n--------------------------------")
                self.results.append(
                    f"Regra: {finding.get('rule_id', '-')}"
                )
                self.results.append(
                    f"Gravidade: {finding.get('severity', '-')}"
                )
                self.results.append(
                    f"Problema: {finding.get('title') or finding.get('name', '-')}"
                )
                self.results.append(
                    f"Arquivo: {finding.get('file', '-')}"
                )
                self.results.append(
                    f"Linha: {finding.get('line', '-')}"
                )
                self.results.append(
                    f"Descrição: {finding.get('description', '-')}"
                )

        errors = result.get("errors", [])

        if errors:
            self.results.append("\n\nAGENTES COM ERRO")

            for error in errors:
                self.results.append(
                    f"\n{error.get('agent')}: {error.get('error')}"
                )

        self.findings_label.setText(
            f"{result.get('total_findings', 0)} possíveis problemas"
        )

        if result.get("success"):
            self.status_label.setText("● ANÁLISE CONCLUÍDA")
        else:
            self.status_label.setText("● ANÁLISE COM FALHAS")

    def show_error(self, message):
        self.status_label.setText("● ERRO NA ANÁLISE")
        self.results.append("\n\nERRO:")
        self.results.append(message)

    def worker_finished(self):
        self.progress.hide()
        self.analyze_button.setEnabled(True)
        self.refresh_button.setEnabled(True)
        self.folder_button.setEnabled(True)

        self.worker = None


if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = HermesDashboard()
    window.show()

    sys.exit(app.exec())
