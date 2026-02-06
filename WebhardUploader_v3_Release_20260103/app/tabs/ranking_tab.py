from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QSpinBox, QScrollArea, QComboBox, QTableWidget, QTableWidgetItem, QHeaderView
class RankingTab(QWidget):
    def __init__(self, site_names, parent=None):
        super().__init__(parent)
        area=QScrollArea(); area.setWidgetResizable(True)
        inner=QWidget(); area.setWidget(inner)
        v=QVBoxLayout(inner)
        row=QHBoxLayout()
        self.site=QComboBox(); self.site.addItems(site_names); row.addWidget(QLabel("사이트")); row.addWidget(self.site)
        self.category=QComboBox(); row.addWidget(QLabel("카테고리")); row.addWidget(self.category,1)
        self.btnFetch=QPushButton("Top N 불러오기"); row.addWidget(self.btnFetch)
        v.addLayout(row)
        self.table=QTableWidget(0,3); self.table.setHorizontalHeaderLabels(["제목","링크","다운수(추정)"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        v.addWidget(self.table,1)
        lay=QVBoxLayout(self); lay.addWidget(area)
