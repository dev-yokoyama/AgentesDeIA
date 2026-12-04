def get_app_stylesheet():
    return """
    * {
        font-family: 'Inter', 'Arial';
        color: #E5E7EB;
    }

    QWidget {
        background-color: #0B1120;
    }

    #Sidebar {
        background-color: #111827;
        border-right: 1px solid #263449;
    }

    #Brand {
        color: #A78BFA;
        font-size: 25px;
        font-weight: bold;
    }

    #BrandSubtitle {
        color: #64748B;
        font-size: 10px;
    }

    #NavButton {
        background-color: transparent;
        color: #9CA3AF;
        text-align: left;
        padding: 13px;
        border: none;
        border-radius: 9px;
        font-size: 13px;
    }

    #NavButton:hover {
        background-color: #1F2937;
        color: white;
    }

    #NavButton[active="true"] {
        background-color: #312E81;
        color: #C4B5FD;
        font-weight: bold;
    }

    #PageTitle {
        font-size: 25px;
        font-weight: bold;
        color: #F9FAFB;
    }

    #Subtitle {
        font-size: 12px;
        color: #94A3B8;
    }

    #Panel {
        background-color: #151F32;
        border: 1px solid #263449;
        border-radius: 13px;
    }

    #MetricValue {
        font-size: 27px;
        font-weight: bold;
        color: #FFFFFF;
    }

    #MetricLabel {
        font-size: 12px;
        color: #94A3B8;
    }

    #SectionTitle {
        font-size: 16px;
        font-weight: bold;
        color: #F9FAFB;
    }

    #Status {
        color: #A78BFA;
        font-size: 12px;
        font-weight: bold;
    }

    QTextEdit, QLineEdit, QListWidget {
        background-color: #111827;
        border: 1px solid #334155;
        border-radius: 9px;
        padding: 10px;
        font-size: 13px;
        selection-background-color: #6D5CE8;
    }

    QTextEdit:focus, QLineEdit:focus {
        border: 1px solid #8B5CF6;
    }

    QPushButton {
        background-color: #6D5CE8;
        color: white;
        border: none;
        border-radius: 8px;
        padding: 11px 16px;
        font-weight: bold;
    }

    QPushButton:hover {
        background-color: #7C6CF0;
    }

    QPushButton:disabled {
        background-color: #374151;
        color: #9CA3AF;
    }

    QListWidget::item {
        padding: 9px;
        border-bottom: 1px solid #263449;
    }

    QScrollBar:vertical {
        background: #111827;
        width: 7px;
    }

    QScrollBar::handle:vertical {
        background: #475569;
        border-radius: 3px;
        min-height: 25px;
    }

    QScrollBar::add-line:vertical,
    QScrollBar::sub-line:vertical {
        height: 0;
    }
    """
