# -*- coding: utf-8 -*-
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QSplitter, QListWidget, QListWidgetItem, QLabel,
    QComboBox, QPushButton, QGroupBox, QGridLayout, QTableWidget, QTableWidgetItem,
    QHeaderView, QAbstractItemView, QFileDialog, QPlainTextEdit, QSpinBox, QRadioButton, QCheckBox
)
from PySide6.QtCore import Qt, QSize
import os

# 공통 임포트 (상대 → 절대 폴백)
try:
    from ..shared.styles import style_button
    from ..shared.constants import SITES_13, PREFILLED_ACCOUNTS
    from ..core.automation import UploaderWorker, UploadJob
except ImportError:
    from shared.styles import style_button
    from shared.constants import SITES_13, PREFILLED_ACCOUNTS
    from core.automation import UploaderWorker, UploadJob

class UploadTab(QWidget):
    def __init__(self):
        super().__init__()
        main = QVBoxLayout(self)

        # toolbar
        tool = QHBoxLayout()
        self.btn_list_save = QPushButton("리스트 저장"); style_button(self.btn_list_save,"primary")
        self.btn_list_load = QPushButton("불러오기"); style_button(self.btn_list_load,"secondary")
        tool.addWidget(self.btn_list_save); tool.addWidget(self.btn_list_load); tool.addStretch(1)

        self.cmb_delay = QComboBox(); self.cmb_delay.addItems(["0초","60초","120초","180초","300초","600초","900초"])
        tool.addWidget(QLabel("컨텐츠 등록 딜레이 |")); tool.addWidget(self.cmb_delay)

        tool.addSpacing(20)
        tool.addWidget(QLabel("사이트 간 대기:"))
        self.spin_site_wait_min = QSpinBox(); self.spin_site_wait_min.setRange(0, 60); self.spin_site_wait_min.setValue(0)
        self.spin_site_wait_sec = QSpinBox(); self.spin_site_wait_sec.setRange(0, 59); self.spin_site_wait_sec.setValue(0)
        tool.addWidget(self.spin_site_wait_min); tool.addWidget(QLabel("분"))
        tool.addWidget(self.spin_site_wait_sec); tool.addWidget(QLabel("초"))
        main.addLayout(tool)

        split = QSplitter(); split.setSizes([260, 600, 260])

        # left: sites
        left_panel = QWidget()
        from PySide6.QtWidgets import QVBoxLayout as VBox
        l_lay = VBox(left_panel); l_lay.addWidget(QLabel("웹하드 목록"))
        self.site_list = QListWidget()
        for ent in SITES_13:
            item = QListWidgetItem(ent["name"]); item.setData(Qt.UserRole, ent["code"]); item.setCheckState(Qt.Unchecked)
            self.site_list.addItem(item)
        l_lay.addWidget(self.site_list, 1)
        split.addWidget(left_panel)

        # center
        center_panel = QWidget(); c_lay = QVBoxLayout(center_panel)

        # favorites
        fav = QGroupBox("카테고리 즐겨찾기"); grid = QGridLayout(fav)
        self.cat_list = QListWidget(); self.cat_list.addItems(["영화>최신/미개봉","드라마>미니시리즈","애니>가족/유아","애니>연애","영화>국내","+19(성인)"])
        self.btn_cat_add = QPushButton("<-추가"); style_button(self.btn_cat_add,"primary")
        self.btn_cat_del = QPushButton("<-삭제"); style_button(self.btn_cat_del,"danger")
        grid.addWidget(self.cat_list, 0, 0, 3, 1); grid.addWidget(self.btn_cat_add, 0, 1); grid.addWidget(self.btn_cat_del, 1, 1)
        c_lay.addWidget(fav)

        # actions
        row = QHBoxLayout()
        self.btn_file_add = QPushButton("파일등록"); style_button(self.btn_file_add,"secondary")
        self.btn_folder_add = QPushButton("폴더등록"); style_button(self.btn_folder_add,"secondary")
        self.btn_snap_generate = QPushButton("스냅샷 생성"); style_button(self.btn_snap_generate,"warning")
        self.btn_snap_done = QPushButton("스냅샷 생성완료"); style_button(self.btn_snap_done,"success")
        self.btn_start = QPushButton("시작"); style_button(self.btn_start,"success")
        row.addWidget(self.btn_file_add); row.addWidget(self.btn_folder_add); row.addStretch(1)
        row.addWidget(self.btn_snap_generate); row.addWidget(self.btn_snap_done); row.addWidget(self.btn_start)
        c_lay.addLayout(row)

        # items table
        self.items = QTableWidget(0, 4)
        self.items.setHorizontalHeaderLabels(["제목","웹하드 갯수","스냅샷 갯수","업로드진행상태"])
        self.items.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.items.setSelectionBehavior(QAbstractItemView.SelectRows)
        c_lay.addWidget(self.items, 1)

        # bump group (UI only)
        bump = QGroupBox("상단 끌어올리기 설정")
        bg = QGridLayout(bump)
        self.chk_bump_enable = QCheckBox("사용")
        self.rad_bump_all = QRadioButton("전체 컨텐츠"); self.rad_bump_adult = QRadioButton("성인(19+)만")
        self.rad_bump_all.setChecked(True)
        self.cmb_bump_menu = QComboBox(); self.cmb_bump_menu.addItems(["영화>최신","영화>국내","영화>해외","+19>전체"])
        self.cmb_bump_sort = QComboBox(); self.cmb_bump_sort.addItems(["다운수 순","조회수 순","추천 순","최신 순"])
        self.btn_bump_fetch = QPushButton("리스트 불러오기"); style_button(self.btn_bump_fetch,"info")
        self.btn_bump_apply = QPushButton("선택 적용"); style_button(self.btn_bump_apply,"primary")
        bg.addWidget(self.chk_bump_enable, 0, 0)
        bg.addWidget(self.rad_bump_all,   0, 1); bg.addWidget(self.rad_bump_adult, 0, 2)
        bg.addWidget(QLabel("메뉴"), 1, 0); bg.addWidget(self.cmb_bump_menu, 1, 1, 1, 2)
        bg.addWidget(QLabel("정렬 기준"), 2, 0); bg.addWidget(self.cmb_bump_sort, 2, 1, 1, 2)
        bg.addWidget(self.btn_bump_fetch, 3, 1); bg.addWidget(self.btn_bump_apply, 3, 2)
        c_lay.addWidget(bump)

        split.addWidget(center_panel)

        # right: file list + preview
        right_panel = QWidget(); r_lay = QVBoxLayout(right_panel)
        self.filelist = QListWidget(); r_lay.addWidget(self.filelist, 1)
        self.preview = QLabel("스냅샷 미리보기"); self.preview.setMinimumSize(QSize(200, 200))
        self.preview.setStyleSheet("background:white; color:#374151; border:1px solid #d1d5db;")
        self.preview.setAlignment(Qt.AlignCenter)
        r_lay.addWidget(self.preview)
        split.addWidget(right_panel)

        main.addWidget(split, 1)

        # bottom logs
        bottom = QHBoxLayout()
        self.log_msg = QPlainTextEdit(); self.log_msg.setPlaceholderText("메시지")
        self.log_err = QPlainTextEdit(); self.log_err.setPlaceholderText("에러")
        bottom.addWidget(self.log_msg, 3); bottom.addWidget(self.log_err, 2)
        main.addLayout(bottom)

        # wire
        self.btn_file_add.clicked.connect(self.add_files)
        self.btn_folder_add.clicked.connect(self.add_folder)
        self.btn_start.clicked.connect(self.start_upload)

    def add_files(self):
        paths, _ = QFileDialog.getOpenFileNames(self, "업로드할 파일 선택")
        for p in paths: self._add_item_from_path(p)

    def add_folder(self):
        d = QFileDialog.getExistingDirectory(self, "폴더 선택")
        if not d: return
        for root,_,files in os.walk(d):
            for f in files: self._add_item_from_path(os.path.join(root, f))

    def _add_item_from_path(self, path: str):
        row = self.items.rowCount(); self.items.insertRow(row)
        self.items.setItem(row, 0, QTableWidgetItem(os.path.basename(path)))
        self.items.setItem(row, 1, QTableWidgetItem("0"))
        self.items.setItem(row, 2, QTableWidgetItem("0"))
        self.items.setItem(row, 3, QTableWidgetItem("대기"))
        self.filelist.addItem(path)

    # === 자동 업로드 시작 ===
    def start_upload(self):
        # 1) 체크된 사이트
        sites = []
        for i in range(self.site_list.count()):
            it = self.site_list.item(i)
            if it.checkState() == Qt.Checked:
                sites.append(it.data(Qt.UserRole))
        if not sites:
            self.log_err.appendPlainText("업로드 대상 웹하드를 체크하세요.")
            return

        # 2) 파일 수집
        files = [self.filelist.item(i).text() for i in range(self.filelist.count())]
        if not files:
            self.log_err.appendPlainText("업로드할 파일/폴더를 등록하세요.")
            return

        # 3) 딜레이
        delay_map = {"0초":0,"60초":60,"120초":120,"180초":180,"300초":300,"600초":600,"900초":900}
        delay_sec = delay_map.get(self.cmb_delay.currentText(), 0)

        # 4) MVP — 첫 사이트만
        site = sites[0]
        self.log_msg.appendPlainText(f"[{site}] 업로드 시작 (파일 {len(files)}개, 딜레이 {delay_sec}s)")

        jobs = [UploadJob(site_code=site, file_paths=files, delay_sec=delay_sec)]

        # 5) 계정: 우선 프리필에서 사용
        username = password = None
        for s, _, uid, pw in PREFILLED_ACCOUNTS:
            if s == site:
                username, password = uid, pw
                break

        self.worker = UploaderWorker(jobs, username=username, password=password)
        self.worker.log.connect(lambda s: self.log_msg.appendPlainText(s))
        self.worker.error.connect(lambda e: self.log_err.appendPlainText(e))
        self.worker.done_one_site.connect(lambda s: self.log_msg.appendPlainText(f"[{s}] 완료"))
        self.worker.start()
