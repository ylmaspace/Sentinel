"""Lightweight live resource chart; informational only."""
import psutil
from collections import deque
from PySide6.QtCore import QTimer
from PySide6.QtGui import QPainter, QPen, QColor
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QFrame


class ResourceChart(QWidget):
    def __init__(self, title: str, metric: str) -> None:
        super().__init__()
        self.metric = metric
        self.values = deque([0.0] * 60, maxlen=60)
        panel = QFrame()
        panel.setObjectName("ChartPanel")
        layout = QVBoxLayout(panel)
        heading = QLabel(title)
        heading.setObjectName("ChartTitle")
        self.value_label = QLabel("—")
        self.value_label.setObjectName("ChartValue")
        layout.addWidget(heading)
        layout.addWidget(self.value_label)
        self.chart = _Plot(self.values)
        layout.addWidget(self.chart)
        outer = QVBoxLayout(self)
        outer.addWidget(panel)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh)
        self.timer.start(1500)
        self.refresh()

    def refresh(self):
        try:
            value = (
                psutil.cpu_percent(interval=None)
                if self.metric == "cpu"
                else psutil.virtual_memory().percent
            )
            self.values.append(float(value))
            self.value_label.setText(f"{value:.0f}%")
            self.chart.update()
        except Exception:
            self.value_label.setText("Unavailable")


class _Plot(QWidget):
    def __init__(self, values):
        super().__init__()
        self.values = values
        self.setMinimumHeight(115)

    def paintEvent(self, event):
        painter = QPainter()
        if not painter.begin(self):
            return
        try:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            rect = self.rect().adjusted(8, 8, -8, -8)
            painter.setPen(QPen(QColor("#293647"), 1))
            painter.drawRect(rect)

            vals = list(self.values)
            if len(vals) < 2:
                return

            painter.setPen(QPen(self.palette().highlight().color(), 2))
            points = []
            for i, v in enumerate(vals):
                x = rect.left() + i * rect.width() / (len(vals) - 1)
                y = rect.bottom() - max(0, min(100, v)) * rect.height() / 100
                points.append((int(x), int(y)))
            for a, b in zip(points, points[1:]):
                painter.drawLine(a[0], a[1], b[0], b[1])
        finally:
            painter.end()
