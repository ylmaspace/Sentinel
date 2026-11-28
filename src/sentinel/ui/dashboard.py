"""Visual overview dashboard with colored telemetry and icon-style cues."""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame
from sentinel.ui.components.cards import InfoCard
from sentinel.ui.resource_chart import ResourceChart


class Dashboard(QWidget):
    def __init__(self, scan_count: int, trusted_count: int, on_scan) -> None:
        super().__init__()
        layout = QVBoxLayout(self); layout.setSpacing(15)
        intro = QHBoxLayout()
        heading = QVBoxLayout()
        title = QLabel("◈  System overview"); title.setObjectName("PageTitle")
        subtitle = QLabel("Live resource telemetry and local analysis activity."); subtitle.setObjectName("Muted")
        heading.addWidget(title); heading.addWidget(subtitle)
        badge = QLabel("●  LOCAL • READ-ONLY"); badge.setObjectName("StatusBadge")
        intro.addLayout(heading, 1); intro.addWidget(badge); layout.addLayout(intro)
        cards = QHBoxLayout(); cards.setSpacing(11)
        cards.addWidget(InfoCard("◉  Recorded scans", str(scan_count), "▣  Stored locally"))
        cards.addWidget(InfoCard("◆  Trust records", str(trusted_count), "⌁  Exact hash decisions"))
        cards.addWidget(InfoCard("⚑  Security analysis", "LIMITED", "◌  No behavior engine / full-system scan"))
        layout.addLayout(cards)
        section = QLabel("▥  SYSTEM PERFORMANCE"); section.setObjectName("SectionHeader"); layout.addWidget(section)
        charts = QHBoxLayout(); charts.setSpacing(12)
        charts.addWidget(ResourceChart("◉  CPU utilization", "cpu"), 1)
        charts.addWidget(ResourceChart("▤  Memory utilization", "memory"), 1)
        layout.addLayout(charts)
        panel = QFrame(); panel.setObjectName("AccentCard")
        pl = QVBoxLayout(panel); pl.setContentsMargins(18,18,18,18); pl.setSpacing(10)
        hero = QLabel("⌕  File analysis"); hero.setObjectName("AccentTitle")
        desc = QLabel("Select a file for identity and limited static evidence. No execution or automatic actions.")
        desc.setObjectName("AccentText"); desc.setWordWrap(True)
        action = QPushButton("▣  Choose file to analyze"); action.clicked.connect(on_scan)
        pl.addWidget(hero); pl.addWidget(desc); pl.addWidget(action)
        layout.addWidget(panel)
        note = QLabel("ⓘ  System telemetry is informational—not malware detection or a safety score.")
        note.setObjectName("Muted"); note.setWordWrap(True); layout.addWidget(note)
        layout.addStretch()
