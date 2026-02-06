from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QSpinBox, QCheckBox, QComboBox, QPushButton, QListWidget
class PromotionTab(QWidget):
    def __init__(self, site_keys, parent=None):
        super().__init__(parent)
        v=QVBoxLayout(self)
        row=QHBoxLayout()
        row.addWidget(QLabel("사이트")); self.site=QComboBox(); self.site.addItems(site_keys); row.addWidget(self.site)
        row.addWidget(QLabel("주기(분)")); self.interval=QSpinBox(); self.interval.setRange(5,180); self.interval.setValue(30); row.addWidget(self.interval)
        self.use_free=QCheckBox("무료 상위아이템 자동 사용"); self.use_free.setChecked(True); row.addWidget(self.use_free)
        self.use_paid=QCheckBox("유료 자동구매(주의)"); self.use_paid.setChecked(False); row.addWidget(self.use_paid)
        self.btnApply=QPushButton("스케줄 적용"); row.addWidget(self.btnApply)
        v.addLayout(row)
        self.status=QListWidget(); v.addWidget(self.status,1)
