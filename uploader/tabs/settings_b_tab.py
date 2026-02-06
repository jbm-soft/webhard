# -*- coding: utf-8 -*-
from PySide6.QtWidgets import QWidget, QVBoxLayout, QGroupBox, QGridLayout, QRadioButton, QPushButton

try:
    from ..shared.styles import style_button
except ImportError:
    from shared.styles import style_button

class SettingsBTab(QWidget):
    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        grp2 = QGroupBox("편리 기능, 업로드 순서 설정")
        g2 = QGridLayout(grp2)
        self.btn_open_bigfile_popup = QPushButton("빅파일 업로드 창 강제 띄우기"); style_button(self.btn_open_bigfile_popup, "info")
        self.rad_order_normal = QRadioButton("차례대로 업로드"); self.rad_order_normal.setChecked(True)
        self.rad_order_fast_delay = QRadioButton("딜레이 빠른 순서로 업로드 (콘텐츠 등록 딜레이만 적용)")
        g2.addWidget(self.btn_open_bigfile_popup, 0, 0, 1, 2)
        g2.addWidget(self.rad_order_normal, 1, 0)
        g2.addWidget(self.rad_order_fast_delay, 2, 0, 1, 2)
        lay.addWidget(grp2); lay.addStretch(1)
