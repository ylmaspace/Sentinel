"""Read-only process and resource inventory in the current user context."""
import psutil
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem, QPushButton,
)


class ProcessView(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        title = QLabel("Process monitor")
        title.setObjectName("PageTitle")
        layout.addWidget(title)
        info = QLabel(
            "Basic process and resource inventory. CPU and memory figures are informational, "
            "not a malware verdict. Access is limited to data exposed to this process."
        )
        info.setObjectName("Muted")
        info.setWordWrap(True)
        layout.addWidget(info)
        refresh = QPushButton("Refresh")
        refresh.clicked.connect(self.refresh)
        layout.addWidget(refresh)
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Process", "PID", "Memory (MB)", "CPU (%)"])
        self.table.setObjectName("ProcessTable")
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSortingEnabled(True)
        layout.addWidget(self.table)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh)
        self.timer.start(5000)
        # Prime per-process CPU counters; subsequent refreshes report intervals.
        for proc in psutil.process_iter():
            try:
                proc.cpu_percent(interval=None)
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
        self.refresh()

    def refresh(self):
        rows = []
        for proc in psutil.process_iter(["pid", "name", "memory_info"]):
            try:
                info = proc.info
                mem = info.get("memory_info")
                cpu = proc.cpu_percent(interval=None)
                rows.append((
                    str(info.get("name") or "Unknown"),
                    str(info.get("pid")),
                    f"{mem.rss / 1048576:.1f}" if mem else "—",
                    f"{cpu:.1f}",
                ))
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
        rows.sort(key=lambda row: row[0].casefold())
        self.table.setSortingEnabled(False)
        self.table.setRowCount(len(rows))
        for i, row in enumerate(rows):
            for j, value in enumerate(row):
                self.table.setItem(i, j, QTableWidgetItem(value))
        self.table.setSortingEnabled(True)
