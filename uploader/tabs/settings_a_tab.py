# -*- coding: utf-8 -*-
from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QGroupBox, QGridLayout, QCheckBox, QRadioButton,
    QLabel, QSpinBox, QPushButton, QListWidget, QListWidgetItem, QAbstractItemView, QFontComboBox
)
from PySide6.QtCore import Qt

try:
    from ..shared.styles import style_button
except ImportError:
    from shared.styles import style_button

class SettingsATab(QWidget):
    def __init__(self):
        super().__init__()
        root = QHBoxLayout(self)

        # left column
        left = QVBoxLayout()
        grp_file = QGroupBox("파일 등록 옵션")
        gl = QGridLayout(grp_file)
        self.chk_move_to_named_folder = QCheckBox("파일명으로 폴더 생성 후 이동")
        self.rad_split = QRadioButton("파일 분할 등록"); self.rad_bundle = QRadioButton("파일 묶음 등록")
        self.rad_split.setChecked(True)
        self.chk_images_to_body = QCheckBox("images 폴더안 이미지 내용에 등록")
        gl.addWidget(self.chk_move_to_named_folder, 0, 0, 1, 2)
        gl.addWidget(self.rad_split, 1, 0); gl.addWidget(self.rad_bundle, 1, 1)
        gl.addWidget(self.chk_images_to_body, 2, 0, 1, 2)
        left.addWidget(grp_file)

        grp_snap = QGroupBox("스냅샷 설정 (동영상 파일인 경우)")
        gs = QGridLayout(grp_snap)
        self.chk_snap_preview = QCheckBox("스냅샷 보기 설정")
        self.rad_snap_force = QRadioButton("무조건 생성")
        self.rad_snap_none = QRadioButton("생성 안함")
        self.rad_snap_when_none = QRadioButton("스냅샷이 없을때만 생성")
        self.rad_snap_force.setChecked(True)
        gs.addWidget(self.chk_snap_preview, 0, 0, 1, 3)
        gs.addWidget(self.rad_snap_force, 1, 0); gs.addWidget(self.rad_snap_none, 1, 1); gs.addWidget(self.rad_snap_when_none, 1, 2)
        gs.addWidget(QLabel("이미지 한장에 몰아넣기"), 2, 0, 1, 3)
        gs.addWidget(QLabel("가로"), 3, 0); self.spin_grid_x = QSpinBox(); self.spin_grid_x.setRange(1, 10); self.spin_grid_x.setValue(2); gs.addWidget(self.spin_grid_x, 3, 1)
        gs.addWidget(QLabel("세로"), 3, 2); self.spin_grid_y = QSpinBox(); self.spin_grid_y.setRange(1, 10); self.spin_grid_y.setValue(3); gs.addWidget(self.spin_grid_y, 3, 3)
        gs.addWidget(QLabel("스냅샷 수"), 3, 4); self.spin_snap_n = QSpinBox(); self.spin_snap_n.setRange(1, 30); self.spin_snap_n.setValue(3); gs.addWidget(self.spin_snap_n, 3, 5)

        grp_board = QGroupBox("보드설정")
        gb = QGridLayout(grp_board)
        self.btn_bg = QPushButton("바탕색 선택"); style_button(self.btn_bg, "secondary")
        self.spin_title_h = QSpinBox(); self.spin_title_h.setRange(0, 300); self.spin_title_h.setValue(105)
        self.spin_width = QSpinBox(); self.spin_width.setRange(200, 3000); self.spin_width.setValue(700)
        gb.addWidget(QLabel("바탕색"), 0, 0); gb.addWidget(self.btn_bg, 0, 1)
        gb.addWidget(QLabel("타이틀높이"), 1, 0); gb.addWidget(self.spin_title_h, 1, 1)
        gb.addWidget(QLabel("가로 사이즈"), 2, 0); gb.addWidget(self.spin_width, 2, 1)

        grp_font = QGroupBox("폰트설정")
        gf = QGridLayout(grp_font)
        self.spin_font = QSpinBox(); self.spin_font.setRange(6,64); self.spin_font.setValue(27)
        self.btn_font_color = QPushButton("색상 선택"); style_button(self.btn_font_color, "secondary")
        self.font_combo = QFontComboBox()
        self.btn_font_reset = QPushButton("기본설정"); style_button(self.btn_font_reset, "secondary")
        gf.addWidget(QLabel("사이즈"), 0, 0); gf.addWidget(self.spin_font, 0, 1)
        gf.addWidget(QLabel("색상"), 1, 0); gf.addWidget(self.btn_font_color, 1, 1)
        gf.addWidget(QLabel("폰트명"), 2, 0); gf.addWidget(self.font_combo, 2, 1, 1, 2)
        gf.addWidget(self.btn_font_reset, 0, 2)

        left.addWidget(grp_snap); left.addWidget(grp_board); left.addWidget(grp_font); left.addStretch(1)

        # right: order list
        right = QVBoxLayout()
        grp_body = QGroupBox("본문 내용 등록 및 순서 설정")
        rb = QVBoxLayout(grp_body)
        self.body_list = QListWidget()
        for name in ["상단 고정 이미지", "스냅샷", "내용 입력(내용.txt)", "내용 입력(내용2.txt)", "하단 고정 이미지"]:
            item = QListWidgetItem(name)
            item.setFlags(item.flags() | Qt.ItemIsDragEnabled | Qt.ItemIsEnabled | Qt.ItemIsSelectable)
            self.body_list.addItem(item)
        self.body_list.setDragDropMode(QAbstractItemView.InternalMove)
        rb.addWidget(self.body_list)
        right.addWidget(grp_body); right.addStretch(1)

        root.addLayout(left, 2); root.addLayout(right, 1)
