"""Live resource charts; color encodes load bands, not security verdicts."""
import psutil
from collections import deque
from PySide6.QtCore import QTimer
from PySide6.QtGui import QPainter, QPen
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QFrame


class ResourceChart(QWidget):
    def __init__(self, title: str, metric: str) -> None:
        super().__init__(); self.metric=metric; self.values=deque([0.0]*60,maxlen=60)
        panel=QFrame(); panel.setObjectName("ChartPanel")
        layout=QVBoxLayout(panel); heading=QLabel(title); heading.setObjectName("ChartTitle")
        self.value_label=QLabel("—"); layout.addWidget(heading); layout.addWidget(self.value_label)
        self.chart=_Plot(self.values); layout.addWidget(self.chart)
        outer=QVBoxLayout(self); outer.addWidget(panel)
        self.timer=QTimer(self); self.timer.timeout.connect(self.refresh); self.timer.start(1500); self.refresh()
    def refresh(self):
        try:
            value=psutil.cpu_percent(interval=None) if self.metric=="cpu" else psutil.virtual_memory().percent
            self.values.append(float(value))
            band="Low" if value<50 else "Medium" if value<80 else "High"
            self.value_label.setText(f"{value:.0f}%")
            self.value_label.setObjectName({"Low":"ChartValueLow","Medium":"ChartValueMedium","High":"ChartValueHigh"}[band])
            self.value_label.style().unpolish(self.value_label); self.value_label.style().polish(self.value_label)
            self.chart.update()
        except Exception: self.value_label.setText("Unavailable")


class _Plot(QWidget):
    def __init__(self, values):
        super().__init__(); self.values=values; self.setMinimumHeight(125)
    def paintEvent(self,event):
        painter=QPainter(self); painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect=self.rect().adjusted(10,8,-10,-8)
        painter.setPen(QPen("#293647",1))
        for i in range(1,4):
            y=rect.top()+i*rect.height()/4; painter.drawLine(rect.left(),int(y),rect.right(),int(y))
        vals=list(self.values)
        if len(vals)<2:return
        last=max(vals[-1],0)
        color="#55d98b" if last<50 else "#f5c451" if last<80 else "#ff6577"
        painter.setPen(QPen(color,2))
        points=[]
        for i,v in enumerate(vals):
            x=rect.left()+i*rect.width()/(len(vals)-1)
            y=rect.bottom()-max(0,min(100,v))*rect.height()/100
            points.append((x,y))
        for a,b in zip(points,points[1:]): painter.drawLine(int(a[0]),int(a[1]),int(b[0]),int(b[1]))
