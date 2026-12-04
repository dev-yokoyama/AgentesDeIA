import sys
import json
import sqlite3
import hashlib
from pathlib import Path

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QComboBox, QListWidget, QListWidgetItem,
    QTextBrowser, QSplitter, QMessageBox
)
from PySide6.QtCore import Qt


ROOT = Path(__file__).resolve().parent.parent
REPORTS_DIR = ROOT / "data" / "advanced_reports"
DB_PATH = ROOT / "data" / "hermes_reviews.db"


def connect_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS reviews (
            finding_id TEXT PRIMARY KEY,
            status TEXT NOT NULL,
            note TEXT DEFAULT '',
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    return conn


def get_status(finding_id):
    with connect_db() as conn:
        row = conn.execute(
            "SELECT status FROM reviews WHERE finding_id = ?",
            (finding_id,)
        ).fetchone()
    return row[0] if row else "Pendente"


def save_status(finding_id, status):
    with connect_db() as conn:
        conn.execute("""
            INSERT INTO reviews (finding_id, status, updated_at)
            VALUES (?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(finding_id) DO UPDATE SET
                status = excluded.status,
                updated_at = CURRENT_TIMESTAMP
        """, (finding_id, status))
        conn.commit()


def normalize_finding(item, agent, report):
    if not isinstance(item, dict):
        return None

    rule = item.get("rule_id") or item.get("rule")
    file = item.get("file") or item.get("path")

    if not rule or not file:
        return None

    finding = {
        "rule": str(rule),
        "agent": str(item.get("agent") or agent),
        "title": str(
            item.get("title") or item.get("name") or rule
        ),
        "severity": str(item.get("severity") or "Não informada"),
        "file": str(file),
        "line": item.get("line", "?"),
        "description": str(
            item.get("description") or "Sem descrição disponível."
        ),
        "recommendation": str(
            item.get("recommendation") or
            item.get("suggestion") or
            "Revisar manualmente este trecho."
        ),
        "evidence": str(item.get("evidence") or ""),
        "confidence": str(item.get("confidence") or "Não informada"),
        "report": report
    }

    identity = "|".join([
        finding["rule"],
        finding["file"],
        str(finding["line"]),
        finding["title"]
    ])

    finding["id"] = hashlib.sha256(
        identity.encode("utf-8")
    ).hexdigest()

    return finding


def extract_findings(data, report_name):
    findings = []
    seen = set()

    def walk(value, agent="Geral"):
        if isinstance(value, dict):
            candidate = normalize_finding(value, agent, report_name)

            if candidate and candidate["id"] not in seen:
                seen.add(candidate["id"])
                findings.append(candidate)

            for key, child in value.items():
                next_agent = key.replace("_", " ").title()
                walk(child, next_agent if isinstance(child, (dict, list)) else agent)

        elif isinstance(value, list):
            for child in value:
                walk(child, agent)

    walk(data)
    return findings


def load_reports():
    findings = []

    if not REPORTS_DIR.exists():
        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        return findings

    for file in sorted(REPORTS_DIR.glob("*.json"), reverse=True):
        try:
            data = json.loads(file.read_text(encoding="utf-8"))
            findings.extend(extract_findings(data, file.name))
        except Exception as error:
            print(f"Erro lendo {file.name}: {error}")

    return findings


class ReviewDashboard(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Hermes | Revisão de Análises")
        self.resize(1250, 760)

        self.findings = load_reports()
        self.filtered = []

        self.build_ui()
        self.apply_filters()

    def build_ui(self):
        root = QWidget()
        layout = QVBoxLayout(root)

        title = QLabel("HERMES — CENTRAL DE REVISÃO")
        title.setStyleSheet("font-size: 23px; font-weight: bold;")
        layout.addWidget(title)

        subtitle = QLabel(
            "Analise os resultados, confira as evidências e decida."
        )
        layout.addWidget(subtitle)

        filters = QHBoxLayout()

        self.severity_filter = QComboBox()
        self.severity_filter.addItems([
            "Todas gravidades", "Crítica", "Critical",
            "Alta", "High", "Média", "Medium", "Baixa", "Low"
        ])

        self.agent_filter = QComboBox()
        self.agent_filter.addItems([
            "Todos agentes", "Security Advanced",
            "Testing Advanced", "Security", "Testing",
            "Architecture", "Quality", "Dependency", "Owasp"
        ])

        self.status_filter = QComboBox()
        self.status_filter.addItems([
            "Todos status", "Pendente",
            "Confirmado", "Falso positivo"
        ])

        for label, widget in [
            ("Gravidade:", self.severity_filter),
            ("Agente:", self.agent_filter),
            ("Revisão:", self.status_filter)
        ]:
            filters.addWidget(QLabel(label))
            filters.addWidget(widget)

        refresh = QPushButton("Atualizar relatórios")
        refresh.clicked.connect(self.refresh_reports)
        filters.addWidget(refresh)

        layout.addLayout(filters)

        self.counter = QLabel()
        layout.addWidget(self.counter)

        splitter = QSplitter(Qt.Horizontal)

        self.finding_list = QListWidget()
        self.finding_list.currentRowChanged.connect(self.show_finding)
        splitter.addWidget(self.finding_list)

        detail_widget = QWidget()
        detail_layout = QVBoxLayout(detail_widget)

        self.details = QTextBrowser()
        self.details.setOpenExternalLinks(True)
        detail_layout.addWidget(self.details)

        buttons = QHBoxLayout()

        confirm = QPushButton("Confirmar problema")
        false_positive = QPushButton("Marcar falso positivo")
        pending = QPushButton("Deixar pendente")

        confirm.clicked.connect(
            lambda: self.change_status("Confirmado")
        )
        false_positive.clicked.connect(
            lambda: self.change_status("Falso positivo")
        )
        pending.clicked.connect(
            lambda: self.change_status("Pendente")
        )

        buttons.addWidget(confirm)
        buttons.addWidget(false_positive)
        buttons.addWidget(pending)

        detail_layout.addLayout(buttons)
        splitter.addWidget(detail_widget)
        splitter.setSizes([380, 870])

        layout.addWidget(splitter)

        self.setCentralWidget(root)

        for widget in [
            self.severity_filter,
            self.agent_filter,
            self.status_filter
        ]:
            widget.currentTextChanged.connect(self.apply_filters)

        self.setStyleSheet("""
            QMainWindow, QWidget {
                background: #101522;
                color: #e8ecf5;
                font-size: 13px;
            }
            QComboBox, QListWidget, QTextBrowser {
                background: #192235;
                border: 1px solid #34415a;
                border-radius: 6px;
                padding: 7px;
            }
            QPushButton {
                background: #6656d9;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: #796be8;
            }
        """)

    def refresh_reports(self):
        self.findings = load_reports()
        self.apply_filters()

    def apply_filters(self):
        severity = self.severity_filter.currentText()
        agent = self.agent_filter.currentText()
        status = self.status_filter.currentText()

        self.filtered = []

        for finding in self.findings:
            current_status = get_status(finding["id"])

            if severity != "Todas gravidades":
                if finding["severity"].lower() != severity.lower():
                    continue

            if agent != "Todos agentes":
                if agent.lower() not in finding["agent"].lower():
                    continue

            if status != "Todos status" and current_status != status:
                continue

            self.filtered.append(finding)

        self.finding_list.clear()

        for finding in self.filtered:
            current_status = get_status(finding["id"])
            label = (
                f'[{finding["severity"]}] '
                f'{finding["title"]} — '
                f'{Path(finding["file"]).name}:'
                f'{finding["line"]} ({current_status})'
            )
            item = QListWidgetItem(label)
            item.setData(Qt.UserRole, finding["id"])
            self.finding_list.addItem(item)

        self.counter.setText(
            f"{len(self.filtered)} problemas exibidos | "
            f"{len(self.findings)} encontrados nos relatórios"
        )

        self.details.clear()

    def show_finding(self, row):
        if row < 0 or row >= len(self.filtered):
            self.details.clear()
            return

        finding = self.filtered[row]
        status = get_status(finding["id"])

        html = f"""
        <h2>{finding['title']}</h2>
        <p><b>Regra:</b> {finding['rule']}</p>
        <p><b>Agente:</b> {finding['agent']}</p>
        <p><b>Gravidade:</b> {finding['severity']}</p>
        <p><b>Confiança:</b> {finding['confidence']}</p>
        <hr>
        <h3>Localização</h3>
        <p>{finding['file']}<br>
        Linha: <b>{finding['line']}</b></p>
        <h3>O que foi identificado</h3>
        <p>{finding['description']}</p>
        <h3>Evidência encontrada</h3>
        <pre>{finding['evidence'] or 'Nenhuma evidência textual registrada.'}</pre>
        <h3>Como revisar/corrigir</h3>
        <p>{finding['recommendation']}</p>
        <hr>
        <p><b>Status da sua revisão:</b> {status}</p>
        <p><b>Relatório:</b> {finding['report']}</p>
        <p><i>O resultado é uma indicação automatizada. Confira o código
        antes de confirmar o problema.</i></p>
        """

        self.details.setHtml(html)

    def change_status(self, status):
        row = self.finding_list.currentRow()

        if row < 0 or row >= len(self.filtered):
            QMessageBox.information(
                self, "Hermes", "Selecione um problema primeiro."
            )
            return

        finding = self.filtered[row]
        save_status(finding["id"], status)

        self.apply_filters()

        QMessageBox.information(
            self, "Revisão salva",
            f"Status atualizado para: {status}"
        )


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ReviewDashboard()
    window.show()
    sys.exit(app.exec())
