"""File selection and visually structured, read-only analysis results."""
from __future__ import annotations

import logging
from PySide6.QtCore import QThread, Signal
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFileDialog,
    QProgressBar, QFrame, QScrollArea,
)
from sentinel.core.orchestrator import Orchestrator
from sentinel.storage.scan_repository import ScanRepository
from sentinel.ai.report_explainer import explain
from sentinel.utils.file_utils import format_size


class ScanWorker(QThread):
    completed = Signal(object)
    failed = Signal(str)

    def __init__(self, path: str, repository: ScanRepository) -> None:
        super().__init__()
        self.path = path
        self.repository = repository

    def run(self) -> None:
        try:
            self.completed.emit(Orchestrator(self.repository).analyze(self.path))
        except Exception as exc:
            logging.getLogger(__name__).exception("File analysis failed")
            self.failed.emit(
                f"Analysis could not be completed ({type(exc).__name__}). "
                "Check that the file is accessible."
            )


class ScanView(QWidget):
    def __init__(self, repository: ScanRepository) -> None:
        super().__init__()
        self.repository = repository
        self.selected_path = ""
        self.worker = None
        layout = QVBoxLayout(self)
        layout.setSpacing(14)

        title = QLabel("File scanner")
        title.setObjectName("PageTitle")
        layout.addWidget(title)

        intro = QLabel(
            "Read-only identification and limited static inspection. "
            "SENTINEL never executes, modifies, deletes, quarantines or uploads files."
        )
        intro.setObjectName("Muted")
        intro.setWordWrap(True)
        layout.addWidget(intro)

        actions = QHBoxLayout()
        self.pick = QPushButton("Choose file…")
        self.pick.clicked.connect(self.choose_file)
        self.start = QPushButton("Start local analysis")
        self.start.setEnabled(False)
        self.start.clicked.connect(self.start_scan)
        actions.addWidget(self.pick)
        actions.addWidget(self.start)
        actions.addStretch()
        layout.addLayout(actions)

        self.progress = QProgressBar()
        self.progress.setRange(0, 1)
        self.progress.setValue(0)
        self.progress.setFormat("Ready")
        layout.addWidget(self.progress)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.results = QWidget()
        self.results_layout = QVBoxLayout(self.results)
        self.results_layout.setSpacing(12)
        self.placeholder = QLabel("Choose a file to begin.")
        self.placeholder.setObjectName("EmptyState")
        self.placeholder.setAlignment(__import__("PySide6.QtCore", fromlist=["Qt"]).Qt.AlignmentFlag.AlignCenter)
        self.results_layout.addWidget(self.placeholder)
        self.scroll.setWidget(self.results)
        layout.addWidget(self.scroll, 1)

    def choose_file(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Select a file")
        if path:
            self.selected_path = path
            self.start.setEnabled(True)
            self._clear_results()
            self._section("Selected file", path)
            self.progress.setFormat("File selected")
            self.progress.setRange(0, 1)
            self.progress.setValue(0)

    def _clear_results(self) -> None:
        while self.results_layout.count():
            item = self.results_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

    def _card(self, title: str, body: str, object_name: str = "ResultCard") -> QFrame:
        frame = QFrame()
        frame.setObjectName(object_name)
        card_layout = QVBoxLayout(frame)
        heading = QLabel(title)
        heading.setObjectName("CardHeading")
        content = QLabel(body)
        content.setObjectName("CardContent")
        content.setWordWrap(True)
        content.setTextInteractionFlags(
            __import__("PySide6.QtCore", fromlist=["Qt"]).Qt.TextInteractionFlag.TextSelectableByMouse
        )
        card_layout.addWidget(heading)
        card_layout.addWidget(content)
        return frame

    def _section(self, title: str, body: str, object_name: str = "ResultCard") -> None:
        self.results_layout.addWidget(self._card(title, body, object_name))

    def start_scan(self) -> None:
        if not self.selected_path:
            return
        self.start.setEnabled(False)
        self.pick.setEnabled(False)
        self._clear_results()
        self._section("Analysis in progress", "Calculating file identity and inspecting limited metadata…", "InfoBanner")
        self.progress.setRange(0, 0)
        self.progress.setFormat("Working…")
        self.worker = ScanWorker(self.selected_path, self.repository)
        self.worker.completed.connect(self.show_result)
        self.worker.failed.connect(self.show_error)
        self.worker.finished.connect(self.finished)
        self.worker.start()

    def finished(self) -> None:
        self.progress.setRange(0, 1)
        self.progress.setValue(1)
        self.progress.setFormat("Process finished")
        self.pick.setEnabled(True)
        self.start.setEnabled(bool(self.selected_path))

    def show_error(self, message: str) -> None:
        self._clear_results()
        self._section("Analysis incomplete", message, "WarningBanner")

    def show_result(self, result) -> None:
        self._clear_results()
        identity = result.identity
        risk = str(result.risk).upper()
        warning = (
            "LIMITED ASSESSMENT — this result is not a safety verdict. "
            "The available checks cannot establish whether a file is safe."
        )
        self._section("Assessment", risk.replace("_", " "), "WarningBanner" if risk in {"UNKNOWN", "NO INDICATORS OBSERVED"} else "ResultCard")
        self._section("Important limitation", warning, "WarningBanner")

        facts = QHBoxLayout()
        for heading, value in [
            ("FILE", identity.name),
            ("SIZE", format_size(identity.size)),
            ("TYPE", identity.detected_type),
        ]:
            card = self._card(heading, value)
            facts.addWidget(card)
        facts_widget = QWidget()
        facts_widget.setLayout(facts)
        self.results_layout.addWidget(facts_widget)

        self._section("Scan status", str(result.status.value))
        self._section("SHA-256", identity.sha256)
        self._section("Last modified (UTC)", str(identity.modified_at))

        evidence_text = "\n\n".join(
            f"{item.title}\n{item.detail}" for item in result.evidence
        ) or "No evidence items were produced. This does not imply the file is safe."
        self._section("Evidence collected", evidence_text, "ResultCard")

        limitations = "\n\n".join(str(item) for item in result.limitations) or "No limitations reported."
        self._section("Coverage & limitations", limitations, "WarningBanner")

        self._section("Explanation", explain(result), "ResultCard")
        self.results_layout.addStretch()
