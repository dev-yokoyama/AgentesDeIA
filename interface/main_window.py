from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout,
    QTextEdit, QLineEdit, QPushButton, QFrame,
    QStackedWidget, QListWidget, QGridLayout,
    QSizePolicy, QComboBox, QTabWidget
)

from workers.ai_worker import AIWorker
from database.history_repository import HistoryRepository
from agent.discovery.project_discovery import ProjectDiscovery
from interface.styles import get_app_stylesheet
from workers.security_worker import SecurityAnalysisWorker
from workers.architecture_worker import ArchitectureWorker
from workers.orchestrator_worker import OrchestratorWorker


class MainWindow(QWidget):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Hermes | AI Engineering Assistant")
        self.resize(1180, 760)
        self.setMinimumSize(900, 600)

        self.history_repository = HistoryRepository()
        self.history_repository.create_table()

        self.messages = [
            {
                "role": "system",
                "content": (
                    "Você é o Hermes, um assistente de engenharia de software. "
                    "Responda sempre em português. "
                    "Ajude com Java, Spring Boot, SQL, Python, segurança, "
                    "arquitetura, testes e qualidade de software. "
                    "Explique suas recomendações com clareza. "
                    "Não afirme que analisou arquivos que não recebeu. "
                    "Não invente resultados de ferramentas. "
                    "Quando não souber algo, seja transparente."
                )
            }
        ]

        self.worker = None
        self.current_user_message_id = None
        self.nav_buttons = []

        self.setStyleSheet(get_app_stylesheet())

        self.setup_interface()
        self.load_history()

    # ======================================
    # ESTRUTURA PRINCIPAL
    # ======================================

    def setup_interface(self):
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        sidebar = self.create_sidebar()
        root.addWidget(sidebar)

        self.pages = QStackedWidget()
        root.addWidget(self.pages, 1)

        self.dashboard_page = self.create_dashboard()
        self.chat_page = self.create_chat_page()
        self.agents_page = self.create_agents_page()
        self.projects_page = self.create_projects_page()
        self.analysis_page = self.create_analysis_page()

        self.pages.addWidget(self.dashboard_page)
        self.pages.addWidget(self.chat_page)
        self.pages.addWidget(self.agents_page)
        self.pages.addWidget(self.projects_page)
        self.pages.addWidget(self.analysis_page)

        self.refresh_dashboard()

    # ======================================
    # COMPONENTES VISUAIS
    # ======================================

    def create_panel(self):
        panel = QFrame()
        panel.setObjectName("Panel")
        panel.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Preferred
        )
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(10)
        return panel, layout

    def create_label(self, text, object_name=None):
        label = QLabel(text)
        if object_name:
            label.setObjectName(object_name)
        return label

    def create_page_header(self, title, subtitle):
        layout = QVBoxLayout()
        layout.setSpacing(5)

        layout.addWidget(self.create_label(title, "PageTitle"))
        layout.addWidget(self.create_label(subtitle, "Subtitle"))

        return layout

    def create_metric(self, title, value):
        panel, layout = self.create_panel()

        value_label = self.create_label(str(value), "MetricValue")
        title_label = self.create_label(title, "MetricLabel")

        layout.addWidget(value_label)
        layout.addWidget(title_label)

        return panel, value_label

    # ======================================
    # MENU LATERAL
    # ======================================

    def create_sidebar(self):
        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(235)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(16, 25, 16, 18)
        layout.setSpacing(9)

        layout.addWidget(self.create_label("HERMES", "Brand"))
        layout.addWidget(
            self.create_label(
                "AI ENGINEERING ASSISTANT",
                "BrandSubtitle"
            )
        )

        layout.addSpacing(25)

        navigation = [
            ("⌂   Visão geral", 0),
            ("✉   Conversar com Hermes", 1),
            ("◈   Agentes especialistas", 2),
            ("▣   Projetos monitorados", 3),
            ("⬡   Análises e segurança", 4),
        ]

        for text, index in navigation:
            button = QPushButton(text)
            button.setObjectName("NavButton")
            button.setProperty("active", index == 0)
            button.clicked.connect(
                lambda checked=False, page=index:
                    self.navigate(page)
            )

            self.nav_buttons.append(button)
            layout.addWidget(button)

        layout.addStretch()

        status_panel, status_layout = self.create_panel()
        status_layout.addWidget(
            self.create_label("SISTEMA", "MetricLabel")
        )
        status_layout.addWidget(
            self.create_label("Hermes instalado", "Status")
        )
        status_layout.addWidget(
            self.create_label(
                "Modelo: Llama 3.2 1B",
                "MetricLabel"
            )
        )

        layout.addWidget(status_panel)

        return sidebar

    def navigate(self, index):
        self.pages.setCurrentIndex(index)

        for button_index, button in enumerate(self.nav_buttons):
            button.setProperty("active", button_index == index)
            button.style().unpolish(button)
            button.style().polish(button)

        if index == 0:
            self.refresh_dashboard()

        elif index == 3:
            self.refresh_projects()

    # ======================================
    # DASHBOARD
    # ======================================

    def create_dashboard(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 28, 30, 25)
        layout.setSpacing(20)

        layout.addLayout(
            self.create_page_header(
                "Visão geral",
                "Central de engenharia e inteligência do Hermes"
            )
        )

        metrics = QGridLayout()
        metrics.setSpacing(14)

        panel, self.projects_metric = self.create_metric(
            "Projetos descobertos", "..."
        )
        metrics.addWidget(panel, 0, 0)

        panel, self.agents_metric = self.create_metric(
            "Agentes planejados", "7"
        )
        metrics.addWidget(panel, 0, 1)

        panel, self.model_metric = self.create_metric(
            "Modelo local", "Llama 3.2"
        )
        metrics.addWidget(panel, 0, 2)

        layout.addLayout(metrics)

        activity_panel, activity_layout = self.create_panel()

        activity_layout.addWidget(
            self.create_label("Estado do Hermes", "SectionTitle")
        )

        self.dashboard_status = self.create_label(
            "Aplicativo iniciado. Aguardando integração do monitoramento.",
            "Subtitle"
        )
        self.dashboard_status.setWordWrap(True)
        activity_layout.addWidget(self.dashboard_status)

        layout.addWidget(activity_panel)

        agents_panel, agents_layout = self.create_panel()

        agents_layout.addWidget(
            self.create_label("Equipe de agentes", "SectionTitle")
        )

        agents_layout.addWidget(
            self.create_label(
                "Especialistas que compõem a arquitetura do Hermes.",
                "Subtitle"
            )
        )

        agents_text = QLabel(
            "HERMES ORCHESTRATOR     Coordenador\n"
            "SECURITY AGENT          Segurança\n"
            "ARCHITECTURE AGENT      Arquitetura\n"
            "TESTING AGENT           Testes\n"
            "DATABASE AGENT          Banco de dados\n"
            "PERFORMANCE AGENT       Desempenho\n"
            "CODE QUALITY AGENT      Qualidade"
        )
        agents_text.setStyleSheet(
            "font-size: 13px; line-height: 1.8; color: #CBD5E1;"
        )
        agents_layout.addWidget(agents_text)

        layout.addWidget(agents_panel)
        layout.addStretch()

        return page

    def refresh_dashboard(self):
        try:
            projects = ProjectDiscovery(
                str(Path.home() / "Downloads")
            ).discover()

            self.projects_metric.setText(str(len(projects)))

        except Exception:
            self.projects_metric.setText("Indisponível")

    # ======================================
    # CHAT
    # ======================================

    def create_chat_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 28, 30, 25)
        layout.setSpacing(15)

        layout.addLayout(
            self.create_page_header(
                "Conversar com Hermes",
                "Seu assistente local de engenharia de software"
            )
        )

        self.chat = QTextEdit()
        self.chat.setReadOnly(True)
        self.chat.setPlaceholderText(
            "As conversas com Hermes aparecerão aqui."
        )

        layout.addWidget(self.chat, 1)

        input_layout = QHBoxLayout()

        self.campo = QLineEdit()
        self.campo.setPlaceholderText(
            "Pergunte sobre Java, SQL, arquitetura, segurança..."
        )

        self.botao = QPushButton("Enviar")
        self.botao.setMinimumWidth(110)

        input_layout.addWidget(self.campo, 1)
        input_layout.addWidget(self.botao)

        layout.addLayout(input_layout)

        self.botao.clicked.connect(self.send_message)
        self.campo.returnPressed.connect(self.send_message)

        return page

    def load_history(self):
        saved_messages = self.history_repository.get_messages()

        if not saved_messages:
            self.chat.append(
                "Hermes: Olá! Sou seu assistente local de engenharia. "
                "Como posso ajudar?"
            )
            return

        for message in saved_messages:
            self.messages.append({
                "role": message["role"],
                "content": message["content"]
            })

            label = (
                "Você"
                if message["role"] == "user"
                else "Hermes"
            )

            self.chat.append(
                f"{label}: {message['content']}"
            )

    def send_message(self):
        question = self.campo.text().strip()

        if not question:
            return

        if self.worker is not None and self.worker.isRunning():
            return

        self.campo.clear()
        self.chat.append(f"\nVocê: {question}")

        self.messages.append({
            "role": "user",
            "content": question
        })

        self.current_user_message_id = (
            self.history_repository.save_message(
                "user",
                question
            )
        )

        self.botao.setEnabled(False)
        self.botao.setText("Pensando...")

        self.worker = AIWorker(self.messages.copy())

        self.worker.response_ready.connect(self.show_response)
        self.worker.error_occurred.connect(self.show_error)
        self.worker.finished.connect(self.finish_request)

        self.worker.start()

    def show_response(self, response):
        self.chat.append(f"\nHermes: {response}")

        self.messages.append({
            "role": "assistant",
            "content": response
        })

        try:
            self.history_repository.save_message(
                "assistant",
                response
            )
        except Exception as error:
            self.chat.append(
                f"\nAviso: não foi possível salvar a resposta: {error}"
            )

        self.current_user_message_id = None

    def show_error(self, error):
        self.chat.append(f"\nErro ao consultar a IA: {error}")

        if self.messages and self.messages[-1]["role"] == "user":
            self.messages.pop()

        if self.current_user_message_id is not None:
            try:
                self.history_repository.delete_message(
                    self.current_user_message_id
                )
            except Exception:
                pass

        self.current_user_message_id = None

    def finish_request(self):
        self.botao.setEnabled(True)
        self.botao.setText("Enviar")
        self.worker = None

    # ======================================
    # AGENTES
    # ======================================

    def create_agents_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 28, 30, 25)
        layout.setSpacing(18)

        layout.addLayout(
            self.create_page_header(
                "Agentes especialistas",
                "Módulos especializados da arquitetura multiagentes"
            )
        )

        agents = [
            (
                "Hermes Orchestrator",
                "Coordena tarefas e reúne resultados dos especialistas.",
                "Planejado"
            ),
            (
                "Security Agent",
                "Analisa vulnerabilidades, autenticação e exposição de segredos.",
                "Scanner inicial existente"
            ),
            (
                "Architecture Agent",
                "Examina organização, dependências e responsabilidades.",
                "Em desenvolvimento"
            ),
            (
                "Testing Agent",
                "Identifica lacunas e planeja testes unitários e de integração.",
                "Em desenvolvimento"
            ),
            (
                "Database Agent",
                "Avalia consultas SQL, transações e integridade dos dados.",
                "Planejado"
            ),
            (
                "Performance Agent",
                "Investiga gargalos e oportunidades de otimização.",
                "Planejado"
            ),
            (
                "Code Quality Agent",
                "Examina duplicação, complexidade e manutenção.",
                "Planejado"
            ),
        ]

        grid = QGridLayout()
        grid.setSpacing(14)

        for index, (name, description, status) in enumerate(agents):
            panel, panel_layout = self.create_panel()

            panel_layout.addWidget(
                self.create_label(name, "SectionTitle")
            )

            desc = self.create_label(description, "Subtitle")
            desc.setWordWrap(True)
            panel_layout.addWidget(desc)

            panel_layout.addStretch()

            panel_layout.addWidget(
                self.create_label(status, "Status")
            )

            grid.addWidget(panel, index // 2, index % 2)

        layout.addLayout(grid)
        layout.addStretch()

        return page

    # ======================================
    # PROJETOS
    # ======================================

    def create_projects_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 28, 30, 25)
        layout.setSpacing(15)

        layout.addLayout(
            self.create_page_header(
                "Projetos monitorados",
                "Projetos identificados no diretório Downloads"
            )
        )

        self.project_list = QListWidget()
        layout.addWidget(self.project_list, 1)

        refresh_button = QPushButton("Atualizar projetos")
        refresh_button.clicked.connect(self.refresh_projects)

        layout.addWidget(refresh_button)

        self.refresh_projects()

        return page

    def refresh_projects(self):
        self.project_list.clear()

        try:
            discovery = ProjectDiscovery(
                str(Path.home() / "Downloads")
            )

            projects = discovery.discover()

            if not projects:
                self.project_list.addItem(
                    "Nenhum projeto identificado."
                )
                return

            for project in projects:
                name = project.get("name", "Projeto")
                path = project.get("path", "")
                languages = ", ".join(
                    project.get("languages", [])
                )

                self.project_list.addItem(
                    f"{name}\n{path}\nTecnologias: {languages}"
                )

        except Exception as error:
            self.project_list.addItem(
                f"Erro ao descobrir projetos: {error}"
            )

    # ======================================
    # ANÁLISES
    # ======================================


    def create_analysis_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 28, 30, 25)
        layout.setSpacing(15)

        layout.addLayout(
            self.create_page_header(
                "Análises e segurança",
                "Hermes — agentes especializados em análise de software"
            )
        )

        panel, panel_layout = self.create_panel()

        panel_layout.addWidget(
            self.create_label("Selecionar projeto", "SectionTitle")
        )

        self.security_project_combo = QComboBox()
        panel_layout.addWidget(self.security_project_combo)

        buttons_layout = QHBoxLayout()

        self.security_scan_button = QPushButton(
            "Executar análise de segurança"
        )
        self.security_scan_button.clicked.connect(
            self.run_security_analysis
        )
        buttons_layout.addWidget(self.security_scan_button)

        self.architecture_scan_button = QPushButton(
            "Analisar arquitetura"
        )
        self.architecture_scan_button.clicked.connect(
            self.run_architecture_analysis
        )
        buttons_layout.addWidget(self.architecture_scan_button)

        self.full_analysis_button = QPushButton(
            "Executar análise completa"
        )
        self.full_analysis_button.clicked.connect(
            self.run_full_analysis
        )
        buttons_layout.addWidget(self.full_analysis_button)

        panel_layout.addLayout(buttons_layout)

        self.security_status = self.create_label(
            "Aguardando análise.",
            "Status"
        )
        panel_layout.addWidget(self.security_status)

        layout.addWidget(panel)

        self.analysis_tabs = QTabWidget()

        self.security_results = QTextEdit()
        self.security_results.setReadOnly(True)
        self.security_results.setPlaceholderText(
            "Os resultados de segurança aparecerão aqui."
        )

        self.architecture_results = QTextEdit()
        self.architecture_results.setReadOnly(True)
        self.architecture_results.setPlaceholderText(
            "Os resultados de arquitetura aparecerão aqui."
        )

        self.analysis_tabs.addTab(
            self.security_results, "Segurança"
        )
        self.analysis_tabs.addTab(
            self.architecture_results, "Arquitetura"
        )

        layout.addWidget(self.analysis_tabs, 1)

        self.security_worker = None
        self.architecture_worker = None
        self.orchestrator_worker = None

        self.refresh_security_projects()

        return page

    def refresh_security_projects(self):
        self.security_project_combo.clear()

        try:
            discovery = ProjectDiscovery(
                str(Path.home() / "Downloads")
            )

            projects = discovery.discover()

            for project in projects:
                self.security_project_combo.addItem(
                    project.get("name", "Projeto"),
                    project.get("path")
                )

            if not projects:
                self.security_project_combo.addItem(
                    "Nenhum projeto encontrado",
                    None
                )

        except Exception as error:
            self.security_project_combo.addItem(
                f"Erro: {error}",
                None
            )

    def run_security_analysis(self):
        project_path = self.security_project_combo.currentData()

        if not project_path:
            self.security_status.setText(
                "Selecione um projeto válido."
            )
            return

        if self.security_worker and self.security_worker.isRunning():
            return

        self.security_scan_button.setEnabled(False)
        self.security_scan_button.setText("Analisando segurança...")
        self.security_status.setText(
            "Security Agent está analisando o projeto..."
        )
        self.security_results.clear()
        self.analysis_tabs.setCurrentWidget(self.security_results)

        self.security_worker = SecurityAnalysisWorker(project_path)

        self.security_worker.result_ready.connect(
            self.show_security_results
        )
        self.security_worker.error_occurred.connect(
            self.show_security_error
        )
        self.security_worker.finished.connect(
            self.finish_security_analysis
        )

        self.security_worker.start()

    def show_security_results(self, result):
        findings = result["findings"]

        self.security_status.setText(
            f"Análise de segurança concluída: {result['total']} alertas."
        )

        self.security_results.setPlainText(
            f"PROJETO: {result['project']}\n"
            f"TOTAL: {result['total']}\n"
            f"ALTA GRAVIDADE: {result['high']}\n"
            f"MÉDIA GRAVIDADE: {result['medium']}\n"
            f"BAIXA GRAVIDADE: {result['low']}\n"
            + "\n" + "=" * 55 + "\n"
        )

        if not findings:
            self.security_results.append(
                "Nenhum padrão suspeito foi identificado pelas regras atuais."
            )

        for finding in findings[:200]:
            self.security_results.append(
                f"Problema: {finding['name']}\n"
                f"Regra: {finding['rule_id']}\n"
                f"Gravidade: {finding['severity']}\n"
                f"Arquivo: {finding['file']}\n"
                f"Linha: {finding['line']}\n"
                f"Descrição: {finding['description']}\n"
                + "-" * 55
            )

        if len(findings) > 200:
            self.security_results.append(
                f"Exibindo 200 de {len(findings)} resultados."
            )

        self.security_results.append(
            "\nObservação: análise estática limitada às regras atuais. "
            "Podem existir falsos positivos e problemas não detectados. "
            "Ausência de alertas não garante segurança."
        )

    def show_security_error(self, error):
        self.security_status.setText(
            f"Erro na análise de segurança: {error}"
        )

    def finish_security_analysis(self):
        self.security_scan_button.setEnabled(True)
        self.security_scan_button.setText(
            "Executar análise de segurança"
        )
        self.security_worker = None

    def run_architecture_analysis(self):
        project_path = self.security_project_combo.currentData()

        if not project_path:
            self.security_status.setText(
                "Selecione um projeto válido."
            )
            return

        if self.architecture_worker and self.architecture_worker.isRunning():
            return

        self.architecture_scan_button.setEnabled(False)
        self.architecture_scan_button.setText("Analisando arquitetura...")
        self.security_status.setText(
            "Architecture Agent está examinando a estrutura do projeto..."
        )
        self.architecture_results.clear()
        self.analysis_tabs.setCurrentWidget(self.architecture_results)

        self.architecture_worker = ArchitectureWorker(project_path)

        self.architecture_worker.result_ready.connect(
            self.show_architecture_results
        )
        self.architecture_worker.error_occurred.connect(
            self.show_architecture_error
        )
        self.architecture_worker.finished.connect(
            self.finish_architecture_analysis
        )

        self.architecture_worker.start()

    def show_architecture_results(self, result):
        findings = result["findings"]

        self.security_status.setText(
            f"Análise de arquitetura concluída: {result['total']} observações."
        )

        self.architecture_results.setPlainText(
            f"PROJETO: {result['project']}\n"
            f"ARQUIVOS ANALISADOS: {result['files_analyzed']}\n"
            f"DIRETÓRIOS IDENTIFICADOS: {result['directories_found']}\n"
            f"EXTENSÕES: {', '.join(result['languages']) or 'Nenhuma'}\n"
            f"TOTAL DE OBSERVAÇÕES: {result['total']}\n"
            f"GRAVIDADE ALTA: {result['high']}\n"
            f"GRAVIDADE MÉDIA: {result['medium']}\n"
            f"GRAVIDADE BAIXA: {result['low']}\n"
            + "\n" + "=" * 55 + "\n"
        )

        if not findings:
            self.architecture_results.append(
                "Nenhum dos padrões estruturais configurados foi identificado."
            )

        for finding in findings[:200]:
            self.architecture_results.append(
                f"Problema: {finding['title']}\n"
                f"Regra: {finding['rule_id']}\n"
                f"Gravidade: {finding['severity']}\n"
                f"Arquivo: {finding['file']}\n"
                f"Linha: {finding['line']}\n"
                f"Descrição: {finding['description']}\n"
                + "-" * 55
            )

        if len(findings) > 200:
            self.architecture_results.append(
                f"Exibindo 200 de {len(findings)} resultados."
            )

        self.architecture_results.append(
            "\nObservação: as regras são indicadores estruturais, "
            "não provas de falhas arquiteturais. "
            "A análise não modifica arquivos nem executa o projeto."
        )

    def show_architecture_error(self, error):
        self.security_status.setText(
            f"Erro na análise de arquitetura: {error}"
        )

    def finish_architecture_analysis(self):
        self.architecture_scan_button.setEnabled(True)
        self.architecture_scan_button.setText(
            "Analisar arquitetura"
        )
        self.architecture_worker = None


    # ======================================
    # HERMES ORCHESTRATOR
    # ======================================

    def run_full_analysis(self):
        project_path = self.security_project_combo.currentData()

        if not project_path:
            self.security_status.setText(
                "Selecione um projeto válido."
            )
            return

        workers = [
            self.security_worker,
            self.architecture_worker,
            self.orchestrator_worker,
        ]

        if any(worker is not None and worker.isRunning()
               for worker in workers):
            self.security_status.setText(
                "Já existe uma análise em andamento."
            )
            return

        self.security_scan_button.setEnabled(False)
        self.architecture_scan_button.setEnabled(False)
        self.full_analysis_button.setEnabled(False)

        self.full_analysis_button.setText("Hermes analisando...")
        self.security_status.setText(
            "Hermes Orchestrator iniciou os agentes especializados..."
        )

        self.security_results.clear()
        self.architecture_results.clear()

        self.orchestrator_worker = OrchestratorWorker(project_path)

        self.orchestrator_worker.result_ready.connect(
            self.show_full_analysis_results
        )
        self.orchestrator_worker.error_occurred.connect(
            self.show_full_analysis_error
        )
        self.orchestrator_worker.finished.connect(
            self.finish_full_analysis
        )

        self.orchestrator_worker.start()

    def show_full_analysis_results(self, report):
        security = report["security"]
        architecture = report["architecture"]

        if security is not None:
            self.show_security_results(security)
        else:
            self.security_results.setPlainText(
                "O Security Agent não conseguiu concluir a análise."
            )

        if architecture is not None:
            self.show_architecture_results(architecture)
        else:
            self.architecture_results.setPlainText(
                "O Architecture Agent não conseguiu concluir a análise."
            )

        self.security_status.setText(
            f"Análise completa finalizada — "
            f"{len(report['completed_agents'])} agente(s) concluído(s), "
            f"{report['total_findings']} observações encontradas."
        )

        if report["errors"]:
            for item in report["errors"]:
                self.security_status.setText(
                    self.security_status.text()
                    + f" | Erro em {item['agent']}: {item['error']}"
                )

        self.analysis_tabs.setCurrentWidget(self.security_results)

    def show_full_analysis_error(self, error):
        self.security_status.setText(
            f"Erro no Hermes Orchestrator: {error}"
        )

    def finish_full_analysis(self):
        self.security_scan_button.setEnabled(True)
        self.architecture_scan_button.setEnabled(True)
        self.full_analysis_button.setEnabled(True)

        self.security_scan_button.setText(
            "Executar análise de segurança"
        )
        self.architecture_scan_button.setText(
            "Analisar arquitetura"
        )
        self.full_analysis_button.setText(
            "Executar análise completa"
        )

        self.orchestrator_worker = None

