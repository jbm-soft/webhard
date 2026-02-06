from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QComboBox, QLineEdit, QTextEdit
class SelectorStudioTab(QWidget):
    def __init__(self, site_keys, parent=None):
        super().__init__(parent)
        v=QVBoxLayout(self)
        row=QHBoxLayout()
        self.site=QComboBox(); self.site.addItems(site_keys)
        self.field=QLineEdit(); self.field.setPlaceholderText("selectors.username / upload.title ...")
        self.btnStart=QPushButton("화면에서 집기 시작")
        self.btnSave=QPushButton("선택자 저장")
        row.addWidget(QLabel("사이트")); row.addWidget(self.site); row.addWidget(self.field); row.addWidget(self.btnStart); row.addWidget(self.btnSave)
        v.addLayout(row)
        self.preview=QTextEdit(); self.preview.setReadOnly(True); v.addWidget(self.preview,1)
