"""Dashboard with visual status cards and clear limitations."""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame
from sentinel.ui.components.cards import InfoCard


class Dashboard(QWidget):
    def __init__(self, scan_count: int, trusted_count: int, on_scan) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setSpacing(18)

        intro = QHBoxLayout()
        heading = QVBoxLayout()
        title = QLabel("Analysis overview")
        title.setObjectName("PageTitle")
        subtitle = QLabel("A local workspace for file identity and limited static evidence.")
        subtitle.setObjectName("Muted")
        heading.addWidget(title)
        heading.addWidget(subtitle)
        badge = QLabel("LOCAL • READ-ONLY")
        badge.setObjectName("StatusBadge")
        intro.addLayout(heading, 1)
        intro.addWidget(badge, 0)
        layout.addLayout(intro)

        cards = QHBoxLayout()
        cards.setSpacing(12)
        cards.addWidget(InfoCard("Total scans", str(scan_count), "Recorded locally"))
        cards.addWidget(InfoCard("Trust records", str(trusted_count), "Exact SHA-256 decisions"))
        cards.addWidget(InfoCard("Integrations", "OFFLINE", "No external reputation request configured"))
        layout.addLayout(cards)

        panel = QFrame()
        panel.setObjectName("AccentCard")
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(22, 20, 22, 20)
        panel_layout.setSpacing(9)
        hero = QLabel("◈  File analysis")
        hero.setObjectName("AccentTitle")
        desc = QLabel("Identify a file and review the evidence SENTINEL can actually observe. Unknown results remain unknown.")
        desc.setObjectName("AccentText")
        desc.setWordWrap(True)
        action = QPushButton("Choose a file to analyze")
        action.clicked.connect(on_scan)
        panel_layout.addWidget(hero)
        panel_layout.addWidget(desc)
        panel_layout.addWidget(action)
        layout.addWidget(panel)

        warning = QLabel("⚠  Static inspection is limited. This build does not execute files or perform behavioral analysis.")
        warning.setObjectName("Muted")
        warning.setWordWrap(True)
        layout.addWidget(warning)

        empty = QLabel("◷  Recent activity is available in Reports after a scan.")
        empty.setObjectName("EmptyState")
        layout.addWidget(empty)
        layout.addStretch()
