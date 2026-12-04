import sys
import json
import sqlite3
import subprocess
import hashlib
import html
from pathlib import Path

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QFileDialog, QComboBox,
    QListWidget, QListWidgetItem, QTextBrowser, QSplitter,
    QMessageBox, QProgressBar
)

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "data" / "advanced_reports"
DB = ROOT / "data" / "hermes_reviews.db"


def database():
    DB.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS reviews (
            finding_id TEXT PRIMARY KEY,
            status TEXT NOT NULL,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    return conn


def review_status(fid):
    with database() as conn:
        row = conn.execute(
            "SELECT status FROM reviews WHERE finding_id=?",
            (fid,)
        ).fetchone()
    return row[0] if row else "Pendente"


def save_review(fid, status):
    with database() as conn:
        conn.execute("""
            INSERT INTO reviews(finding_id,status,updated_at)
            VALUES(?,?,CURRENT_TIMESTAMP)
            ON CONFLICT(finding_id) DO UPDATE SET
            status=excluded.status,
            updated_at=CURRENT_TIMESTAMP
        """, (fid, status))
        conn.commit()


def extract_findings(data, report_name):
    results = []
    seen = set()

    def walk(value, agent="Geral"):
        if isinstance(value, dict):
            rule = value.get("rule_id") or value.get("rule")
            file = value.get("file") or value.get("path")

            if rule and file:
                identity = "|".join([
                    str(rule), str(file),
                    str(value.get("line", "?")),
                    str(value.get("title", value.get("name", rule)))
                ])
                fid = hashlib.sha256(
                    identity.encode("utf-8")
                ).hexdigest()

                if fid not in seen:
                    seen.add(fid)
                    results.append({
                        "id": fid,
                        "rule": str(rule),
                        "agent": str(value.get("agent") or agent),
                        "title": str(
                            value.get("title") or
                            value.get("name") or rule
                        ),
                        "severity": str(
                            value.get("severity") or "Não informada"
                        ),
                        "file": str(file),
                        "line": str(value.get("line", "?")),
                        "description": str(
                            value.get("description") or
                            "O agente não forneceu uma descrição."
                        ),
                        "evidence": str(value.get("evidence") or ""),
                        "recommendation": str(
                            value.get("recommendation") or
                            "Revisar manualmente."
                        ),
                        "confidence": str(
                            value.get("confidence") or "Não informada"
                        ),
                        "report": report_name
                    })

            for key, child in value.items():
                if isinstance(child, (dict, list)):
                    walk(child, key.replace("_", " ").title())

        elif isinstance(value, list):
            for child in value:
                walk(child, agent)

    walk(data)
    return results


def latest_report():
    REPORTS.mkdir(parents=True, exist_ok=True)
    files = sorted(
        REPORTS.glob("*.json"),
        key=lambda p: p.stat().st_mtime,
        reverse=True
    )
    if not files:
        return None, None

    path = files[0]
    try:
        return json.loads(path.read_text(encoding="utf-8")), path.name
    except Exception:
        return None, None


class AnalysisWorker(QThread):
    finished_analysis = Signal(bool, str)

    def __init__(self, project):
        super().__init__()
        self.project = project

    def run(self):
        try:
            process = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "agent.advanced.integrated_runner",
                    self.project
                ],
                cwd=ROOT,
                capture_output=True,
                text=True,
                timeout=1800
            )

            output = process.stdout + "\n" + process.stderr

            if process.returncode != 0:
                self.finished_analysis.emit(False, output[-9000:])
                return

            self.finished_analysis.emit(True, output[-9000:])

        except subprocess.TimeoutExpired:
            self.finished_analysis.emit(
                False, "A análise excedeu o limite de 30 minutos."
            )
        except Exception as error:
            self.finished_analysis.emit(False, str(error))


class HermesControl(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Hermes | Análise Inteligente de Projetos")
        self.resize(1450, 850)

        self.findings = []
        self.current = None
        self.worker = None
        self.ai_review = ""

        self.build_ui()
        self.load_latest()

    def build_ui(self):
        root = QWidget()
        layout = QVBoxLayout(root)

        title = QLabel("HERMES")
        title.setStyleSheet(
            "font-size:28px;font-weight:bold;color:#a99bff;"
        )
        layout.addWidget(title)

        subtitle = QLabel(
            "Análise automática de segurança, arquitetura, qualidade, "
            "testes e dependências."
        )
        layout.addWidget(subtitle)

        project_row = QHBoxLayout()

        self.project_input = QLineEdit(
            "/home/pedro/Downloads/nexus"
        )
        browse = QPushButton("Selecionar projeto")
        browse.clicked.connect(self.choose_project)

        self.run_button = QPushButton("ANALISAR PROJETO")
        self.run_button.clicked.connect(self.run_analysis)

        project_row.addWidget(self.project_input, 1)
        project_row.addWidget(browse)
        project_row.addWidget(self.run_button)

        layout.addLayout(project_row)

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        layout.addWidget(self.progress)

        self.status_label = QLabel("Pronto para analisar.")
        layout.addWidget(self.status_label)

        filters = QHBoxLayout()

        self.severity_filter = QComboBox()
        self.severity_filter.addItems([
            "Todas gravidades", "Critical", "Crítica",
            "High", "Alta", "Medium", "Média",
            "Low", "Baixa"
        ])

        self.agent_filter = QComboBox()
        self.agent_filter.addItem("Todos agentes")

        self.review_filter = QComboBox()
        self.review_filter.addItems([
            "Todos status", "Pendente",
            "Confirmado", "Falso positivo"
        ])

        for label, control in [
            ("Gravidade", self.severity_filter),
            ("Agente", self.agent_filter),
            ("Revisão", self.review_filter)
        ]:
            filters.addWidget(QLabel(label))
            filters.addWidget(control)

        layout.addLayout(filters)

        self.counter = QLabel()
        layout.addWidget(self.counter)

        splitter = QSplitter(Qt.Horizontal)

        self.problem_list = QListWidget()
        self.problem_list.currentRowChanged.connect(
            self.show_problem
        )
        splitter.addWidget(self.problem_list)

        right = QWidget()
        right_layout = QVBoxLayout(right)

        self.details = QTextBrowser()
        right_layout.addWidget(self.details)

        buttons = QHBoxLayout()

        for label, status in [
            ("Confirmar problema", "Confirmado"),
            ("Falso positivo", "Falso positivo"),
            ("Pendente", "Pendente")
        ]:
            button = QPushButton(label)
            button.clicked.connect(
                lambda checked=False, s=status: self.review(s)
            )
            buttons.addWidget(button)

        right_layout.addLayout(buttons)
        splitter.addWidget(right)
        splitter.setSizes([470, 950])

        layout.addWidget(splitter)

        self.setCentralWidget(root)

        self.severity_filter.currentTextChanged.connect(
            self.apply_filters
        )
        self.agent_filter.currentTextChanged.connect(
            self.apply_filters
        )
        self.review_filter.currentTextChanged.connect(
            self.apply_filters
        )

        self.setStyleSheet("""
            QWidget {
                background:#101522;
                color:#e8ecf5;
                font-size:13px;
            }
            QLineEdit,QComboBox,QListWidget,QTextBrowser {
                background:#192235;
                border:1px solid #34415a;
                border-radius:6px;
                padding:8px;
            }
            QPushButton {
                background:#6656d9;
                color:white;
                border:0;
                border-radius:6px;
                padding:10px;
                font-weight:bold;
            }
            QPushButton:hover { background:#796be8; }
            QProgressBar {
                background:#192235;
                border:1px solid #34415a;
                border-radius:5px;
                text-align:center;
            }
            QProgressBar::chunk { background:#6656d9; }
        """)

    def choose_project(self):
        path = QFileDialog.getExistingDirectory(
            self, "Selecionar projeto", "/home/pedro/Downloads"
        )
        if path:
            self.project_input.setText(path)

    def run_analysis(self):
        project = Path(self.project_input.text()).expanduser()

        if not project.is_dir():
            QMessageBox.warning(
                self, "Projeto inválido",
                "Selecione uma pasta de projeto existente."
            )
            return

        self.run_button.setEnabled(False)
        self.progress.setRange(0, 0)
        self.status_label.setText(
            "Executando todos os agentes automaticamente..."
        )
        self.details.clear()

        self.worker = AnalysisWorker(str(project))
        self.worker.finished_analysis.connect(
            self.analysis_finished
        )
        self.worker.start()

    def analysis_finished(self, success, output):
        self.run_button.setEnabled(True)
        self.progress.setRange(0, 100)
        self.progress.setValue(100 if success else 0)

        if not success:
            self.status_label.setText("A análise encontrou um erro.")
            QMessageBox.critical(
                self, "Erro na análise", output[-5000:]
            )
            return

        self.status_label.setText(
            "Análise concluída. Relatório carregado."
        )
        self.load_latest()

    def load_latest(self):
        data, name = latest_report()

        if data is None:
            self.findings = []
            self.apply_filters()
            self.status_label.setText(
                "Nenhum relatório encontrado. Execute uma análise."
            )
            return

        self.findings = extract_findings(data, name)

        agents = data.get("agents", {}) if isinstance(data, dict) else {}
        ai = agents.get("ai_review", {}) if isinstance(agents, dict) else {}

        if isinstance(ai, dict):
            self.ai_review = str(
                ai.get("review") or ai.get("analysis") or ""
            )
        else:
            self.ai_review = ""

        names = sorted({
            finding["agent"] for finding in self.findings
        })

        self.agent_filter.blockSignals(True)
        self.agent_filter.clear()
        self.agent_filter.addItem("Todos agentes")
        self.agent_filter.addItems(names)
        self.agent_filter.blockSignals(False)

        self.status_label.setText(f"Relatório carregado: {name}")
        self.apply_filters()

    def apply_filters(self):
        severity = self.severity_filter.currentText()
        agent = self.agent_filter.currentText()
        status = self.review_filter.currentText()

        visible = []

        for finding in self.findings:
            if severity != "Todas gravidades":
                if finding["severity"].lower() != severity.lower():
                    continue

            if agent != "Todos agentes" and finding["agent"] != agent:
                continue

            if status != "Todos status":
                if review_status(finding["id"]) != status:
                    continue

            visible.append(finding)

        self.visible = visible
        self.problem_list.clear()

        for finding in visible:
            current_status = review_status(finding["id"])
            label = (
                f"[{finding['severity']}] "
                f"{finding['title']} | "
                f"{Path(finding['file']).name}:{finding['line']} "
                f"| {current_status}"
            )
            item = QListWidgetItem(label)
            item.setData(Qt.UserRole, finding["id"])
            self.problem_list.addItem(item)

        self.counter.setText(
            f"{len(visible)} problemas exibidos de "
            f"{len(self.findings)} encontrados"
        )
        self.details.clear()

    def show_problem(self, row):
        if row < 0 or row >= len(self.visible):
            self.current = None
            self.details.clear()
            return

        finding = self.visible[row]
        self.current = finding

        safe = lambda value: html.escape(str(value))

        self.details.setHtml(f"""
        <h1>{safe(finding['title'])}</h1>
        <p><b>Regra:</b> {safe(finding['rule'])}</p>
        <p><b>Agente:</b> {safe(finding['agent'])}</p>
        <p><b>Gravidade:</b> {safe(finding['severity'])}</p>
        <p><b>Confiança:</b> {safe(finding['confidence'])}</p>
        <hr>
        <h2>Localização exata</h2>
        <p>{safe(finding['file'])}</p>
        <p>Linha: <b>{safe(finding['line'])}</b></p>
        <h2>Explicação</h2>
        <p>{safe(finding['description'])}</p>
        <h2>Evidência registrada pelo agente</h2>
        <pre>{safe(finding['evidence'] or 'Não registrada')}</pre>
        <h2>Recomendação</h2>
        <p>{safe(finding['recommendation'])}</p>
        <hr>
        <p><b>Sua revisão:</b> {safe(review_status(finding['id']))}</p>
        <p><b>Relatório:</b> {safe(finding['report'])}</p>
        <p>Confira o código original antes de confirmar o problema.
        A análise automatizada pode produzir falsos positivos.</p>
        """)

    def review(self, status):
        if not self.current:
            QMessageBox.information(
                self, "Hermes", "Selecione um problema."
            )
            return

        save_review(self.current["id"], status)
        self.apply_filters()

        QMessageBox.information(
            self, "Hermes", f"Revisão salva: {status}"
        )


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = HermesControl()
    window.show()
    sys.exit(app.exec())
