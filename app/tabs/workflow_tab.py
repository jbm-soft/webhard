from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTextEdit, QComboBox
class WorkflowTab(QWidget):
    def __init__(self, site_keys, parent=None):
        super().__init__(parent)
        v=QVBoxLayout(self)
        row=QHBoxLayout()
        row.addWidget(QLabel("사이트")); self.site=QComboBox(); self.site.addItems(site_keys); row.addWidget(self.site)
        self.btn=QPushButton("워크플로우 테스트"); row.addWidget(self.btn)
        v.addLayout(row)
        self.log=QTextEdit(); self.log.setReadOnly(True); v.addWidget(self.log,1)
