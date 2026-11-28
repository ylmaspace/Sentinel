"""Read-only process/resource inventory in the current user context."""
import psutil
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem, QPushButton, QHBoxLayout, QLineEdit
from PySide6.QtCore import Qt

class ProcessView(QWidget):
    def __init__(self):
        super().__init__()
        layout=QVBoxLayout(self); layout.setSpacing(10)
        title=QLabel("Process monitor"); title.setObjectName("PageTitle"); layout.addWidget(title)
        info=QLabel("Live, read-only inventory of visible processes and resource usage. This is telemetry—not a malware verdict. No elevated/system inspection.")
        info.setObjectName("Muted"); info.setWordWrap(True); layout.addWidget(info)
        toolbar=QHBoxLayout()
        self.search=QLineEdit(); self.search.setPlaceholderText("Filter by process name or PID…"); self.search.textChanged.connect(self.apply_filter)
        refresh=QPushButton("Refresh now"); refresh.clicked.connect(self.refresh)
        toolbar.addWidget(self.search,1); toolbar.addWidget(refresh); layout.addLayout(toolbar)
        self.summary=QLabel("Collecting initial sample…"); self.summary.setObjectName("SectionHeader"); layout.addWidget(self.summary)
        self.table=QTableWidget(0,4); self.table.setHorizontalHeaderLabels(["Process","PID","Memory (MB)","CPU (%)"])
        self.table.setObjectName("ProcessTable"); self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows); self.table.setAlternatingRowColors(True)
        self.table.setSortingEnabled(True); self.table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.table,1)
        self._rows=[]
        self.timer=QTimer(self); self.timer.timeout.connect(self.refresh); self.timer.start(2500)
        self.refresh()
    def refresh(self):
        rows=[]; total_cpu=0.0
        for proc in psutil.process_iter(["pid","name","memory_info"]):
            try:
                cpu=proc.cpu_percent(interval=None)
                info=proc.info; mem=info.get("memory_info")
                rows.append((str(info.get("name") or "Unknown"),str(info.get("pid")),f"{mem.rss/1048576:.1f}" if mem else "—",f"{cpu:.1f}"))
                total_cpu+=cpu
            except (psutil.NoSuchProcess,psutil.AccessDenied,psutil.ZombieProcess):
                continue
        rows.sort(key=lambda r:r[0].casefold()); self._rows=rows
        self.summary.setText(f"{len(rows)} visible processes  •  refreshed every 2.5 seconds  •  per-process CPU is sampled")
        self.apply_filter()
    def apply_filter(self):
        needle=self.search.text().strip().casefold() if hasattr(self,"search") else ""
        rows=[r for r in self._rows if needle in r[0].casefold() or needle in r[1]]
        self.table.setSortingEnabled(False); self.table.setRowCount(len(rows))
        for i,row in enumerate(rows):
            for j,value in enumerate(row):
                item=QTableWidgetItem(value)
                if j in (1,2,3):
                    item.setTextAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignVCenter)
                self.table.setItem(i,j,item)
        self.table.setSortingEnabled(True)
