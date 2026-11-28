"""Main shell for the SENTINEL control center."""
from pathlib import Path
from PySide6.QtWidgets import QHBoxLayout, QLabel, QMainWindow, QPushButton, QStackedWidget, QVBoxLayout, QWidget
from sentinel.storage.database import Database
from sentinel.storage.scan_repository import ScanRepository
from sentinel.storage.trust_repository import TrustRepository
from sentinel.ui.dashboard import Dashboard
from sentinel.ui.report_view import ReportView
from sentinel.ui.scan_view import ScanView
from sentinel.ui.settings_view import SettingsView
from sentinel.ui.trust_view import TrustView
from sentinel.ui.process_view import ProcessView


class MainWindow(QMainWindow):
    def __init__(self, database: Database) -> None:
        super().__init__()
        self.database = database
        self.scans = ScanRepository(database)
        self.trust = TrustRepository(database)
        self.setWindowTitle("SENTINEL — Control Center")
        self.resize(1280, 850)
        self.setMinimumSize(980, 680)
        style = Path(__file__).parent / "styles" / "theme.qss"
        if style.is_file():
            self.setStyleSheet(style.read_text(encoding="utf-8"))
        root = QWidget()
        outer = QVBoxLayout(root)
        header = QLabel("◈  SENTINEL     /     CONTROL CENTER")
        header.setObjectName("Header")
        outer.addWidget(header)
        body = QHBoxLayout()
        sidebar = QVBoxLayout()
        sidebar.setSpacing(7)
        self.stack = QStackedWidget()
        self.pages = [
            Dashboard(self.scans.count(), len(self.trust.list_all()), lambda: self.navigate(1)),
            ScanView(self.scans),
            ProcessView(),
            ReportView(self.scans),
            TrustView(self.trust),
            SettingsView(),
        ]
        labels = ["◈  Overview", "⌕  File Scanner", "◉  Process Monitor", "▤  Reports", "◆  Trust Registry", "⚙  Settings"]
        for index, (label, page) in enumerate(zip(labels, self.pages)):
            button = QPushButton(label)
            button.setObjectName("NavButton")
            button.setCheckable(True)
            button.clicked.connect(lambda _checked=False, i=index: self.navigate(i))
            sidebar.addWidget(button)
            self.nav_buttons.append(button) if hasattr(self, "nav_buttons") else None
            if not hasattr(self, "nav_buttons"):
                self.nav_buttons = [button]
            self.stack.addWidget(page)
        sidebar.addStretch()
        body.addLayout(sidebar, 1)
        body.addWidget(self.stack, 5)
        outer.addLayout(body, 1)
        footer = QLabel("READ-ONLY MONITORING  •  UNKNOWN IS NOT CLEAN  •  NO AUTOMATIC ACTIONS")
        footer.setObjectName("Footer")
        outer.addWidget(footer)
        self.setCentralWidget(root)
        self.navigate(0)

    def navigate(self, index: int) -> None:
        if not 0 <= index < self.stack.count():
            return
        self.stack.setCurrentIndex(index)
        for i, button in enumerate(self.nav_buttons):
            button.setChecked(i == index)
        if index == 0:
            old = self.pages[0]
            replacement = Dashboard(self.scans.count(), len(self.trust.list_all()), lambda: self.navigate(1))
            self.stack.removeWidget(old)
            old.deleteLater()
            self.pages[0] = replacement
            self.stack.insertWidget(0, replacement)
            self.stack.setCurrentIndex(0)
